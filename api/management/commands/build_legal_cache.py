from django.core.management.base import BaseCommand

from ...services.scrape_service import scrape_on_demand


class Command(BaseCommand):
    help = "Build or refresh the local legal articles cache by scraping seed sources."

    def add_arguments(self, parser):
        parser.add_argument('--query', type=str, default='cyber harassment rights complaint fraud consumer act',
                            help='Seed query terms to guide initial scraping')
        parser.add_argument('--limit', type=int, default=50, help='Maximum items to attempt (soft)')

    def handle(self, *args, **options):
        query = options['query']
        self.stdout.write(self.style.NOTICE(f"Scraping with query: {query}"))
        arts = scrape_on_demand(query, budget=8)
        self.stdout.write(self.style.SUCCESS(f"Saved/updated {len(arts)} articles"))

