from django.core.management.base import BaseCommand
from self_help.models import SelfHelpContent

class Command(BaseCommand):
    help = 'Seeds initial self-help content'

    def handle(self, *args, **kwargs):
        content_items = [
            {
                'title': 'The ABC Model of CBT',
                'content_type': 'CBT',
                'content': 'The ABC model is a basic CBT technique to identify and change irrational thoughts. A stands for Activating Event, B stands for Beliefs, and C stands for Consequences. By analyzing these, you can modify your emotional response.',
            },
            {
                'title': 'Box Breathing Exercise',
                'content_type': 'BREATHING',
                'content': '1. Inhale for 4 seconds.\n2. Hold for 4 seconds.\n3. Exhale for 4 seconds.\n4. Hold for 4 seconds.\nRepeat this cycle for 5 minutes to calm your nervous system.',
            },
            {
                'title': 'Morning Gratitude Journal',
                'content_type': 'JOURNAL',
                'content': 'Start your day by writing down three things you are grateful for. They can be as simple as a good cup of coffee or a kind word from a friend. Practicing gratitude regularly improves long-term happiness.',
            },
            {
                'title': 'Understanding Anxiety',
                'content_type': 'ARTICLE',
                'content': 'Anxiety is a natural response to stress. It consists of physical symptoms, thoughts, and behaviors. Learning to recognize these patterns is the first step toward managing it effectively.',
            },
        ]

        for item in content_items:
            SelfHelpContent.objects.get_or_create(
                title=item['title'],
                defaults={
                    'content_type': item['content_type'],
                    'content': item['content']
                }
            )
        
        self.stdout.write(self.style.SUCCESS('Successfully seeded self-help content'))
