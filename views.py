# api/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables from .env file
load_dotenv()

# Configure the Gemini API
try:
    genai.configure(api_key=os.environ["GEMINI_API_KEY"])
    model = genai.GenerativeModel('gemini-pro')
except Exception as e:
    print(f"Error configuring Gemini API: {e}")
    model = None

# This is our Master Prompt, designed to guide the AI
# It uses a Role-based and Instructional style
PROMPT_TEMPLATE = """
**Role:** You are "Lexi," an AI-powered legal rights assistant for young people.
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

class LegalAssistantView(APIView):
    def post(self, request, *args, **kwargs):
        situation = request.data.get('situation', '')

        if not situation:
            return Response(
                {"error": "No situation description provided."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not model:
             return Response(
                {"error": "AI model is not configured correctly. Check API key."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        try:
            # Format the full prompt with the user's situation
            full_prompt = PROMPT_TEMPLATE.format(situation=situation)
            
            # Call the AI
            ai_response = model.generate_content(full_prompt)
            
            # Parse the AI's text response
            response_text = ai_response.text
            
            # Simple parsing logic based on our template's headers
            summary = response_text.split("Your Rights:")[0].replace("Summary:", "").strip()
            rights_part = response_text.split("Your Rights:")[1].split("Next Steps:")[0].strip()
            steps_part = response_text.split("Next Steps:")[1].split("Please remember,")[0].strip()

            rights = [r.strip() for r in rights_part.split('\n') if r.strip()]
            next_steps = [s.strip() for s in steps_part.split('\n') if s.strip()]

            # Structure the final response
            structured_response = {
                "summary": summary,
                "rights": rights,
                "next_steps": next_steps,
                "disclaimer": "Please remember, I am an AI assistant and not a lawyer. This is for informational purposes only and is not legal advice. It's always best to consult with a qualified legal professional for serious matters."
            }

            return Response(structured_response, status=status.HTTP_200_OK)

        except Exception as e:
            # Handle potential errors from the API call
            return Response(
                {"error": f"An error occurred while processing with the AI: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )