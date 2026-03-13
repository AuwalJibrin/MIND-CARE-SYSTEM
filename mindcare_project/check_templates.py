import os
import django
from django.conf import settings
from django.template import engines

# Mock settings for template checking
if not settings.configured:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    settings.configure(
        DEBUG=True,
        BASE_DIR=BASE_DIR,
        TEMPLATES=[{
            'BACKEND': 'django.template.backends.django.DjangoTemplates',
            'DIRS': [os.path.join(BASE_DIR, 'templates')],
            'APP_DIRS': True,
        }],
        INSTALLED_APPS=[
            'crispy_forms',
            'crispy_bootstrap5',
            'django_bootstrap5',
        ],
    )
    django.setup()

def check_templates(directory):
    engine = engines['django']
    errors = []
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith('.html'):
                path = os.path.join(root, file)
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        template_code = f.read()
                        engine.from_string(template_code)
                except Exception as e:
                    errors.append(f"Error in {path}: {e}")
    return errors

if __name__ == "__main__":
    project_dir = r"c:\Users\user\Desktop\mindcare\mindcare_project"
    print(f"Checking templates in {project_dir}...")
    
    # Check global templates
    global_errors = check_templates(os.path.join(project_dir, 'templates'))
    
    # Check app templates
    app_errors = []
    for app in ['accounts', 'dashboard', 'mood', 'chatbot', 'therapy', 'self_help', 'home', 'payments']:
        app_tpl_dir = os.path.join(project_dir, app, 'templates')
        if os.path.exists(app_tpl_dir):
            app_errors.extend(check_templates(app_tpl_dir))
            
    all_errors = global_errors + app_errors
    if not all_errors:
        print("No template syntax errors found.")
    else:
        print(f"Found {len(all_errors)} errors:")
        for err in all_errors:
            print(err)
