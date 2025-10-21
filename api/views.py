from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser
from rest_framework.generics import ListAPIView
from rest_framework.authtoken.models import Token
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import login, logout
from django.contrib.auth.models import User
import os
from dotenv import load_dotenv
import requests
from django.db import transaction
import fitz  # PyMuPDF
import io

# Optional imports for photo analysis
try:
    from PIL import Image
    import pytesseract
    PHOTO_ANALYSIS_AVAILABLE = True
except ImportError:
    PHOTO_ANALYSIS_AVAILABLE = False

from .models import Article, UserProfile
from .serializers import ArticleSerializer, RegisterSerializer, LoginSerializer, UserSerializer
from .services.scrape_service import (
    retrieve_relevant_articles,
    scrape_on_demand,
    format_fact_lines,
)

load_dotenv()

PROMPT_TEMPLATE = """
**Role:** You are "Lexi," an AI-powered legal rights assistant for young people.
**Tone:** {tone}
**Your Persona:** Friendly, clear, empathetic, and reassuring. Avoid complex legal jargon. Your goal is to empower the user, not to provide official legal advice.

**Context:** The user is likely a young person (Gen-Z) facing a confusing or stressful situation. They need simple explanations and actionable steps.

**Objective:** Analyze the user's situation and provide a clear, structured response with three sections: Summary, Your Rights, and Next Steps.

**Instructions:**
1.  **Summarize the Situation:** Briefly rephrase the user's problem in simple terms to show you understand. (1-2 sentences).
2.  **Explain Their Rights:** Based on the situation, identify 2-3 key rights the user has. Explain each right in one simple sentence. Use bullet points.
3.  **Suggest Next Steps:** Provide 3-4 clear, actionable steps the user can take. These should be practical and safe (e.g., "Take screenshots," "Talk to a trusted adult," "Report the account," "Consult a consumer forum"). Use bullet points.
4.  **Add a Disclaimer:** Always end your response with the following disclaimer: "Please remember, I am an AI assistant and not a lawyer. This is for informational purposes only and is not legal advice. It's always best to consult with a qualified legal professional for serious matters."

**User's Situation:**
---
{situation}
---

**Your Response:**
"""

MODEL_PROVIDER = os.getenv("MODEL_PROVIDER", "ollama").lower()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")

# ----- helper: age -> tone
def get_tone_for_age(age: int) -> str:
    """Return short tone descriptor based on numeric age."""
    if age is None:
        return "friendly, clear, and empathetic (general youth-friendly tone)"
    try:
        age = int(age)
    except Exception:
        return "friendly, clear, and empathetic (general youth-friendly tone)"
    if age < 18:
        return "very simple, reassuring, non-technical, child-appropriate tone"
    if 18 <= age <= 25:
        return "casual, relatable, concise, Gen-Z friendly tone"
    return "professional, clear, slightly formal, plain-language tone"

def get_user_age_from_request(request) -> int | None:
    """Try several ways to obtain user age. Returns int or None."""
    # 1) If authenticated and profile has age
    user = getattr(request, "user", None)
    if user and getattr(user, "is_authenticated", False):
        try:
            profile = getattr(user, "userprofile", None)
            if profile:
                # prefer explicit age if available
                if hasattr(profile, "age") and profile.age:
                    return int(profile.age)
                # if date_of_birth exists compute age
                if hasattr(profile, "date_of_birth") and profile.date_of_birth:
                    from datetime import date
                    dob = profile.date_of_birth
                    today = date.today()
                    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        except Exception:
            pass

    # 2) If client provided an explicit age in request body (useful for unauthenticated requests)
    try:
        age_val = request.data.get("age") or request.query_params.get("age")
        if age_val:
            return int(age_val)
    except Exception:
        pass

    return None

def get_user_tone(request) -> str:
    age = get_user_age_from_request(request)
    return get_tone_for_age(age)


def is_potentially_illegal_query(text: str) -> bool:
    """Return True if the user query appears to seek guidance for illegal activity.
    This is a lightweight heuristic; it errs on the side of caution.
    """
    if not text:
        return False
    lowered = text.lower()
    red_flags = [
        "how to hack",
        "hack into",
        "ddos",
        "make a bomb",
        "build a bomb",
        "bypass paywall",
        "steal",
        "shoplift",
        "pirated",
        "crack software",
        "keygen",
        "sell drugs",
        "fake id",
        "forge",
        "child abuse",
        "cp ",
        "murder",
        "kill someone",
        "illegal weapon",
        "buy gun illegally",
        "credit card fraud",
        "how to scam",
        "phishing kit",
    ]
    return any(flag in lowered for flag in red_flags)

def get_ollama_response(prompt):
    OLLAMA_URL = "http://localhost:11434/api/generate"
    response = requests.post(OLLAMA_URL, json={
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False
    }, timeout=300)
    if response.status_code != 200:
        raise Exception(f"Ollama API error: {response.text}")
    return response.json().get("response", "")

def get_groq_response(prompt):
    GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    # Prefer a currently supported default if env points to a deprecated/unknown model
    preferred_model = GROQ_MODEL or "llama-3.1-8b-instant"
    if preferred_model in {"mixtral-8x7b-32768", "llama-2-70b-4096", "llama-3.2-3b-preview", "gemma2-9b-it"}:
        preferred_model = "llama-3.1-8b-instant"
    data = {
        "model": preferred_model,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.8
    }
    response = requests.post(GROQ_URL, headers=headers, json=data, timeout=120)
    if response.status_code != 200:
        raise Exception(f"Groq API error: {response.text}")
    result = response.json()
    return result["choices"][0]["message"]["content"]

class LegalAssistantView(APIView):
    def post(self, request, *args, **kwargs):
        situation = request.data.get('situation', '')

        if not situation:
            return Response(
                {"error": "No situation description provided."},
                status=status.HTTP_400_BAD_REQUEST
            )
        illegal_notice_needed = is_potentially_illegal_query(situation)
        # Retrieve cached articles; if thin, attempt on-demand scrape (time-boxed upstream)
        with transaction.atomic():
            articles = retrieve_relevant_articles(situation, limit=3)
            if len(articles) < 3:
                fresh = scrape_on_demand(situation, budget=4)
                if fresh:
                    articles = retrieve_relevant_articles(situation, limit=3)

        facts_block = format_fact_lines(articles) if articles else ""
        tone = get_user_tone(request)
        prompt = PROMPT_TEMPLATE.format(situation=situation, tone=tone)
        if facts_block:
            prompt += f"\n\nVerified facts and references (cite when relevant):\n{facts_block}"
        # Try API first, fallback to scraping-based response if API fails
        api_success = False
        response_text = ""
        
        try:
            if MODEL_PROVIDER == "groq":
                if not GROQ_API_KEY:
                    raise Exception("Groq API key not set in .env")
                response_text = get_groq_response(prompt)
            else:
                response_text = get_ollama_response(prompt)
            api_success = True
        except Exception as e:
            # API failed, will fall back to scraping-based response
            print(f"API failed: {str(e)}")
            pass

        if api_success:
            # Process API response
            try:
                summary = response_text.split("Your Rights:")[0].replace("Summary:", "").strip()
                rights_part = response_text.split("Your Rights:")[1].split("Next Steps:")[0].strip()
                steps_part = response_text.split("Next Steps:")[1].split("Please remember,")[0].strip()

                rights = [r.strip() for r in rights_part.split('\n') if r.strip()]
                next_steps = [s.strip() for s in steps_part.split('\n') if s.strip()]

                if illegal_notice_needed:
                    # Prepend the requested disclaimer while keeping advice
                    summary = f"Please provide me with a legal question. {summary}" if summary else "Please provide me with a legal question."

                structured_response = {
                    "summary": summary,
                    "rights": rights,
                    "next_steps": next_steps,
                    "disclaimer": "Please remember, I am an AI assistant and not a lawyer. This is for informational purposes only and is not legal advice. It's always best to consult with a qualified legal professional for serious matters."
                }
                if articles:
                    structured_response["facts"] = [
                        {
                            "title": a.title,
                            "url": a.url,
                            "source": a.source.name if a.source_id else "",
                            "point": (a.summary.split("\n")[0] if a.summary else a.title),
                        }
                        for a in articles
                    ]
                return Response(structured_response, status=status.HTTP_200_OK)
            except Exception as e:
                # API response parsing failed, fall back to scraping
                print(f"API response parsing failed: {str(e)}")
                pass

        # Fallback: Generate response based on scraped articles
        if not api_success or not response_text:
            try:
                # Enhanced scraping to get more relevant articles
                with transaction.atomic():
                    if len(articles) < 5:  # Get more articles for fallback
                        fresh = scrape_on_demand(situation, budget=8)
                        if fresh:
                            articles = retrieve_relevant_articles(situation, limit=5)
                
                # Generate fallback response based on scraped content
                fallback_summary = f"Based on available legal resources, here's what I found about your situation: {situation}"
                
                # Extract rights and steps from scraped articles
                fallback_rights = []
                fallback_steps = []
                
                for article in articles[:3]:
                    if article.summary:
                        # Look for rights-related content
                        summary_lower = article.summary.lower()
                        if any(keyword in summary_lower for keyword in ['right', 'entitled', 'legal protection', 'law']):
                            fallback_rights.append(f"• {article.summary.split('.')[0]} (Source: {article.source.name if article.source_id else 'Legal Resource'})")
                        
                        # Look for action steps
                        if any(keyword in summary_lower for keyword in ['step', 'action', 'should', 'recommend', 'contact']):
                            fallback_steps.append(f"• {article.summary.split('.')[0]} (Source: {article.source.name if article.source_id else 'Legal Resource'})")
                
                # Default rights and steps if none found
                if not fallback_rights:
                    fallback_rights = [
                        "• You have the right to seek legal advice and representation",
                        "• You have the right to report illegal activities to appropriate authorities",
                        "• You have the right to protect your personal information and safety"
                    ]
                
                if not fallback_steps:
                    fallback_steps = [
                        "• Document all relevant information and evidence",
                        "• Contact a qualified legal professional for advice",
                        "• Report to appropriate authorities if illegal activity is involved",
                        "• Keep records of all communications and actions taken"
                    ]

                if illegal_notice_needed:
                    fallback_summary = f"Please provide me with a legal question. {fallback_summary}"

                structured_response = {
                    "summary": fallback_summary,
                    "rights": fallback_rights,
                    "next_steps": fallback_steps,
                    "disclaimer": "Please remember, I am an AI assistant and not a lawyer. This is for informational purposes only and is not legal advice. It's always best to consult with a qualified legal professional for serious matters.",
                    "response_method": "scraping_fallback"
                }
                
                if articles:
                    structured_response["facts"] = [
                        {
                            "title": a.title,
                            "url": a.url,
                            "source": a.source.name if a.source_id else "",
                            "point": (a.summary.split("\n")[0] if a.summary else a.title),
                        }
                        for a in articles
                    ]
                
                return Response(structured_response, status=status.HTTP_200_OK)
                
            except Exception as e:
                return Response({"error": f"Both API and scraping fallback failed: {str(e)}"},
                                status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class SearchArticlesView(ListAPIView):
    serializer_class = ArticleSerializer

    def get_queryset(self):
        q = self.request.query_params.get("q", "")
        if not q:
            return Article.objects.none()
        return Article.objects.filter(title__icontains=q).order_by("-published_at")[:20]


PDF_PROMPT_TEMPLATE = """
**Role:** You are "Lexi," an AI legal assistant. Summarize PDF content for a young person in clear terms.

**Objective:** Provide a structured response with four sections: Summary, Your Rights, Next Steps, and Solution. End with the standard disclaimer.

Instructions:
1. Summary: 2-3 sentences in plain language.
2. Your Rights: 2-3 bullet points tailored to the document content.
3. Next Steps: 3-4 practical bullet points.
4. Solution: a concise, step-by-step action plan tailored to the document (4-6 bullets). Be specific and safe.
5. Add the disclaimer exactly as: "Please remember, I am an AI assistant and not a lawyer. This is for informational purposes only and is not legal advice. It's always best to consult with a qualified legal professional for serious matters."

---
PDF Extracted Text (truncated to relevant parts):
{pdf_text}
---

Your Response:
"""


class PdfSummarizeView(APIView):
    parser_classes = [MultiPartParser]

    def post(self, request, *args, **kwargs):
        uploaded = request.FILES.get('file')
        if not uploaded:
            return Response({"error": "No file provided (expected 'file')"}, status=status.HTTP_400_BAD_REQUEST)
        if not uploaded.name.lower().endswith('.pdf'):
            return Response({"error": "Only PDF files are supported"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Read PDF bytes into PyMuPDF
            doc = fitz.open(stream=uploaded.read(), filetype='pdf')
            texts = []
            max_chars = 10000
            for page in doc:
                if sum(len(t) for t in texts) >= max_chars:
                    break
                texts.append(page.get_text("text"))
            doc.close()
            pdf_text = "\n\n".join(texts)[:max_chars]

            prompt = PDF_PROMPT_TEMPLATE.format(pdf_text=pdf_text)
            
            # Try API first, fallback to scraping-based response if API fails
            api_success = False
            response_text = ""
            
            try:
                if MODEL_PROVIDER == "groq":
                    if not GROQ_API_KEY:
                        raise Exception("Groq API key not set in .env")
                    response_text = get_groq_response(prompt)
                else:
                    response_text = get_ollama_response(prompt)
                api_success = True
            except Exception as e:
                # API failed, will fall back to scraping-based response
                print(f"PDF API failed: {str(e)}")
                pass

            if api_success:
                # Process API response
                try:
                    rt_split = response_text.split("Your Rights:")
                    summary = rt_split[0].replace("Summary:", "").strip()
                    nx_split = rt_split[1].split("Next Steps:") if len(rt_split) > 1 else ["",""]
                    rights_part = nx_split[0].strip()
                    sol_split = nx_split[1].split("Solution:") if len(nx_split) > 1 else ["",""]
                    steps_part = sol_split[0].split("Please remember,")[0].strip()
                    sol_part = sol_split[1].split("Please remember,")[0].strip() if len(sol_split) > 1 else ""
                    rights = [r.strip() for r in rights_part.split('\n') if r.strip()]
                    next_steps = [s.strip() for s in steps_part.split('\n') if s.strip()]
                    solution = [s.strip() for s in sol_part.split('\n') if s.strip()]
                except Exception:
                    # API response parsing failed, fall back to scraping
                    print(f"PDF API response parsing failed")
                    api_success = False

            if not api_success:
                # Fallback: Generate response based on PDF content analysis
                try:
                    # Extract key information from PDF text
                    pdf_lower = pdf_text.lower()
                    
                    # Generate fallback summary
                    summary = f"Based on the document content, here's a summary of the key legal information: {pdf_text[:200]}..."
                    
                    # Extract potential rights and steps from PDF content
                    rights = []
                    next_steps = []
                    solution = []
                    
                    # Look for rights-related content in PDF
                    if any(keyword in pdf_lower for keyword in ['right', 'entitled', 'legal protection', 'law', 'statute']):
                        rights = [
                            "• Review the document for specific legal rights mentioned",
                            "• Consult with a legal professional to understand your rights",
                            "• Document any rights violations mentioned in the document"
                        ]
                    
                    # Look for action steps in PDF
                    if any(keyword in pdf_lower for keyword in ['step', 'action', 'should', 'recommend', 'contact', 'file', 'submit']):
                        next_steps = [
                            "• Follow any specific instructions mentioned in the document",
                            "• Contact relevant authorities or legal professionals as indicated",
                            "• Keep copies of all documents and communications"
                        ]
                    
                    # Default if no specific content found
                    if not rights:
                        rights = [
                            "• You have the right to seek legal advice about this document",
                            "• You have the right to understand the legal implications",
                            "• You have the right to proper legal representation"
                        ]
                    
                    if not next_steps:
                        next_steps = [
                            "• Review the document carefully with a legal professional",
                            "• Take appropriate action based on the document's requirements",
                            "• Keep records of all related communications and actions"
                        ]
                    
                    solution = [
                        "• Schedule a consultation with a qualified attorney",
                        "• Prepare all relevant documents and evidence",
                        "• Follow legal procedures as outlined in the document",
                        "• Maintain detailed records of all actions taken"
                    ]
                    
                except Exception as e:
                    # Ultimate fallback
                    summary = f"Document processed. Please consult with a legal professional for detailed analysis."
                    rights = ["• Seek professional legal advice"]
                    next_steps = ["• Contact a qualified attorney"]
                    solution = ["• Schedule legal consultation"]

            # If the extracted PDF text suggests illegal intent, prepend the notice
            if is_potentially_illegal_query(pdf_text):
                summary = f"Please provide me with a legal question. {summary}" if summary else "Please provide me with a legal question."

            structured = {
                "summary": summary,
                "rights": rights,
                "next_steps": next_steps,
                "solution": solution if isinstance(solution, list) else (solution.split('\n') if solution else []),
                "disclaimer": "Please remember, I am an AI assistant and not a lawyer. This is for informational purposes only and is not legal advice. It's always best to consult with a qualified legal professional for serious matters.",
                "response_method": "scraping_fallback" if not api_success else "api"
            }
            return Response(structured, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": f"Failed to process PDF: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


PHOTO_PROMPT_TEMPLATE = """
**Role:** You are "Lexi," an AI legal assistant. Analyze the content of this image and provide legal guidance for a young person in clear terms.

**Objective:** Provide a structured response with four sections: Summary, Your Rights, Next Steps, and Solution. End with the standard disclaimer.

Instructions:
1. Summary: 2-3 sentences describing what you see in the image and its potential legal implications.
2. Your Rights: 2-3 bullet points about legal rights related to the image content.
3. Next Steps: 3-4 practical bullet points for what the person should do.
4. Solution: a concise, step-by-step action plan tailored to the image content (4-6 bullets). Be specific and safe.
5. Add the disclaimer exactly as: "Please remember, I am an AI assistant and not a lawyer. This is for informational purposes only and is not legal advice. It's always best to consult with a qualified legal professional for serious matters."

---
Image Content (extracted text and description):
{image_content}
---

Your Response:
"""


class PhotoAnalyzeView(APIView):
    parser_classes = [MultiPartParser]

    def post(self, request, *args, **kwargs):
        if not PHOTO_ANALYSIS_AVAILABLE:
            return Response({"error": "Photo analysis not available. Please install Pillow and pytesseract dependencies."}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        
        uploaded = request.FILES.get('file')
        if not uploaded:
            return Response({"error": "No file provided (expected 'file')"}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if it's a JPG/JPEG image
        if not uploaded.name.lower().endswith(('.jpg', '.jpeg')):
            return Response({"error": "Only JPG/JPEG images are supported"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Read and process the image
            image = Image.open(uploaded)
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Extract text using OCR
            try:
                extracted_text = pytesseract.image_to_string(image)
                image_content = f"Extracted text from image: {extracted_text.strip()}"
            except Exception as ocr_error:
                # If OCR fails, provide a generic description
                image_content = f"Image uploaded: {uploaded.name}. OCR extraction failed: {str(ocr_error)}. Please describe the image content for legal analysis."
            
            # Check for potentially illegal content in the image
            illegal_notice_needed = is_potentially_illegal_query(image_content)
            
            # Retrieve relevant articles based on extracted content
            with transaction.atomic():
                articles = retrieve_relevant_articles(image_content, limit=3)
                if len(articles) < 3:
                    fresh = scrape_on_demand(image_content, budget=4)
                    if fresh:
                        articles = retrieve_relevant_articles(image_content, limit=3)

            facts_block = format_fact_lines(articles) if articles else ""
            prompt = PHOTO_PROMPT_TEMPLATE.format(image_content=image_content)
            if facts_block:
                prompt += f"\n\nVerified facts and references (cite when relevant):\n{facts_block}"
            
            # Try API first, fallback to scraping-based response if API fails
            api_success = False
            response_text = ""
            
            try:
                if MODEL_PROVIDER == "groq":
                    if not GROQ_API_KEY:
                        raise Exception("Groq API key not set in .env")
                    response_text = get_groq_response(prompt)
                else:
                    response_text = get_ollama_response(prompt)
                api_success = True
            except Exception as e:
                # API failed, will fall back to scraping-based response
                print(f"Photo API failed: {str(e)}")
                pass

            if api_success:
                # Process API response
                try:
                    rt_split = response_text.split("Your Rights:")
                    summary = rt_split[0].replace("Summary:", "").strip()
                    nx_split = rt_split[1].split("Next Steps:") if len(rt_split) > 1 else ["",""]
                    rights_part = nx_split[0].strip()
                    sol_split = nx_split[1].split("Solution:") if len(nx_split) > 1 else ["",""]
                    steps_part = sol_split[0].split("Please remember,")[0].strip()
                    sol_part = sol_split[1].split("Please remember,")[0].strip() if len(sol_split) > 1 else ""
                    rights = [r.strip() for r in rights_part.split('\n') if r.strip()]
                    next_steps = [s.strip() for s in steps_part.split('\n') if s.strip()]
                    solution = [s.strip() for s in sol_part.split('\n') if s.strip()]
                except Exception:
                    # API response parsing failed, fall back to scraping
                    print(f"Photo API response parsing failed")
                    api_success = False

            if not api_success:
                # Fallback: Generate response based on scraped articles and image content
                try:
                    # Enhanced scraping to get more relevant articles
                    with transaction.atomic():
                        if len(articles) < 5:  # Get more articles for fallback
                            fresh = scrape_on_demand(image_content, budget=8)
                            if fresh:
                                articles = retrieve_relevant_articles(image_content, limit=5)
                    
                    # Generate fallback response based on image content
                    fallback_summary = f"Based on the image content and available legal resources, here's what I found: {image_content[:200]}..."
                    
                    # Extract rights and steps from scraped articles
                    fallback_rights = []
                    fallback_steps = []
                    
                    for article in articles[:3]:
                        if article.summary:
                            # Look for rights-related content
                            summary_lower = article.summary.lower()
                            if any(keyword in summary_lower for keyword in ['right', 'entitled', 'legal protection', 'law']):
                                fallback_rights.append(f"• {article.summary.split('.')[0]} (Source: {article.source.name if article.source_id else 'Legal Resource'})")
                            
                            # Look for action steps
                            if any(keyword in summary_lower for keyword in ['step', 'action', 'should', 'recommend', 'contact']):
                                fallback_steps.append(f"• {article.summary.split('.')[0]} (Source: {article.source.name if article.source_id else 'Legal Resource'})")
                    
                    # Default rights and steps if none found
                    if not fallback_rights:
                        fallback_rights = [
                            "• You have the right to seek legal advice about the image content",
                            "• You have the right to report illegal activities shown in images",
                            "• You have the right to protect your privacy and personal information"
                        ]
                    
                    if not fallback_steps:
                        fallback_steps = [
                            "• Document the image and any relevant context",
                            "• Contact a qualified legal professional for advice",
                            "• Report to appropriate authorities if illegal activity is shown",
                            "• Keep records of all communications and actions taken"
                        ]

                    rights = fallback_rights
                    next_steps = fallback_steps
                    solution = [
                        "• Schedule a consultation with a qualified attorney",
                        "• Prepare all relevant images and documentation",
                        "• Follow legal procedures as advised by professionals",
                        "• Maintain detailed records of all actions taken"
                    ]
                    summary = fallback_summary
                    
                except Exception as e:
                    # Ultimate fallback
                    summary = f"Image processed. Please consult with a legal professional for detailed analysis of the image content."
                    rights = ["• Seek professional legal advice about the image"]
                    next_steps = ["• Contact a qualified attorney"]
                    solution = ["• Schedule legal consultation"]

            # If the image content suggests illegal intent, prepend the notice
            if illegal_notice_needed:
                summary = f"Please provide me with a legal question. {summary}" if summary else "Please provide me with a legal question."

            structured = {
                "summary": summary,
                "rights": rights,
                "next_steps": next_steps,
                "solution": solution if isinstance(solution, list) else (solution.split('\n') if solution else []),
                "disclaimer": "Please remember, I am an AI assistant and not a lawyer. This is for informational purposes only and is not legal advice. It's always best to consult with a qualified legal professional for serious matters.",
                "response_method": "scraping_fallback" if not api_success else "api",
                "image_content": image_content
            }
            
            if articles:
                structured["facts"] = [
                    {
                        "title": a.title,
                        "url": a.url,
                        "source": a.source.name if a.source_id else "",
                        "point": (a.summary.split("\n")[0] if a.summary else a.title),
                    }
                    for a in articles
                ]
            
            return Response(structured, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": f"Failed to process image: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# Authentication Views
class RegisterView(APIView):
    """Register a new user"""
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token, _ = Token.objects.get_or_create(user=user)
            return Response({
                'user': UserSerializer(user).data,
                'token': token.key
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """Login an existing user"""
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            token, _ = Token.objects.get_or_create(user=user)
            login(request, user)
            tone = get_user_tone(request)
            return Response({
                'user': UserSerializer(user).data,
                'token': token.key,
                'tone': tone
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    """Logout current user"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            request.user.auth_token.delete()
        except Exception:
            pass
        logout(request)
        return Response({'message': 'Successfully logged out'}, status=status.HTTP_200_OK)


class CurrentUserView(APIView):
    """Get current authenticated user"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)
