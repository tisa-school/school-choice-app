"""German and Italian reuse the existing UI pipeline without translating authored data."""
import re
from html.parser import HTMLParser
from urllib.parse import parse_qs

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.utils import translation

from .html_localization import localize_html
from .localization import ACTIVE_LOCALES, catalog, text
from .models import InterfacePreference


class LanguagePicker(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hidden = []
        self.languages = {}
        self.in_picker = False
        self.option = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'form' and 'language-picker' in attrs.get('class', ''):
            self.in_picker = True
        if not self.in_picker:
            return
        if tag == 'input' and attrs.get('type') == 'hidden':
            self.hidden.append((attrs['name'], attrs.get('value', '')))
        if tag == 'option':
            self.option = attrs.get('value')

    def handle_data(self, data):
        if self.in_picker and self.option:
            self.languages[self.option] = data.strip()

    def handle_endtag(self, tag):
        if tag == 'option':
            self.option = None
        if tag == 'form':
            self.in_picker = False


class GermanItalianTests(TestCase):
    def test_registered_language_names_and_intl_formats(self):
        self.assertEqual(ACTIVE_LOCALES['de'], ('Deutsch', 'de', 'de-DE'))
        self.assertEqual(ACTIVE_LOCALES['it'], ('Italiano', 'it', 'it-IT'))
        picker = LanguagePicker()
        picker.feed(self.client.get('/').content.decode())
        self.assertEqual(picker.languages['de'], 'Deutsch')
        self.assertEqual(picker.languages['it'], 'Italiano')

    def test_catalogue_parity_nonempty_and_placeholders(self):
        english = catalog('en')
        for locale in ('de', 'it'):
            localized = catalog(locale)
            self.assertEqual(set(localized), set(english))
            self.assertGreater(sum(localized[key] != value for key, value in english.items()), 1900)
            for key, value in localized.items():
                self.assertIsInstance(value, str)
                self.assertTrue(value.strip(), (locale, key))
                self.assertEqual(sorted(re.findall(r'\{value\d+\}', key)), sorted(re.findall(r'\{value\d+\}', value)), (locale, key))

    def test_brand_and_names_are_not_rewritten(self):
        for locale in ('de', 'it'):
            for key, value in catalog('en').items():
                for name in ('Unicorn School', 'TK-ZONE', 'TK-Zone'):
                    if name in value:
                        self.assertIn(name, catalog(locale)[key], (locale, key))
            response = self.client.get('/about/', {'lang': locale})
            for name in ('Daniel', 'Sophia', 'Rosie', 'Zehra Yilmaz'):
                self.assertContains(response, name)

    def test_public_page_flow_and_metadata(self):
        cases = {'de': ('Schulen finden', 'Aktivitäten', 'Gespeichert'),
                 'it': ('Trova scuole', 'Attività', 'Salvati')}
        for locale, labels in cases.items():
            client = Client()
            for path in ('/', '/discover/activities/', '/schools/', '/schools/compare/', '/saved/', '/finder/', '/community/', '/about/', '/accounts/login/', '/demo/'):
                with self.subTest(locale=locale, path=path):
                    response = client.get(path, {'lang': locale})
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response['Content-Language'], locale)
                    self.assertContains(response, f'lang="{locale}"')
                    self.assertContains(response, f'data-intl-locale="{ACTIVE_LOCALES[locale][2]}"')
                    self.assertContains(response, 'dir="ltr"')
                    for label in labels:
                        self.assertIn(label, response.context['ui_catalog'].values())
            self.assertContains(client.get('/'), catalog(locale)['Big discoveries for little explorers.'])

    def test_regional_aliases_use_canonical_language_and_cookie(self):
        for alias, locale in (('de-DE', 'de'), ('de-AT', 'de'), ('de-CH', 'de'), ('it-IT', 'it'), ('it-CH', 'it')):
            client = Client()
            response = client.get('/about/', {'lang': alias})
            self.assertEqual(response['Content-Language'], locale)
            self.assertEqual(response.cookies['tkzone_language'].value, locale)
            self.assertEqual(client.get('/schools/')['Content-Language'], locale)

    def test_cookie_survives_navigation_and_invalid_query(self):
        for locale in ('de', 'it'):
            client = Client()
            response = client.get('/about/', {'lang': locale})
            cookie = response.cookies['tkzone_language']
            self.assertTrue(cookie['httponly'])
            self.assertEqual(cookie['samesite'], 'Lax')
            self.assertEqual(client.get('/finder/')['Content-Language'], locale)
            self.assertEqual(client.get('/saved/?lang=invalid')['Content-Language'], locale)

    def test_account_language_survives_another_browser(self):
        user = User.objects.create_user(username='language-test-parent')
        for locale in ('de', 'it'):
            client = Client()
            client.force_login(user)
            client.get('/about/', {'lang': locale})
            self.assertEqual(InterfacePreference.objects.get(user=user).language, locale)
            other_browser = Client()
            other_browser.force_login(user)
            response = other_browser.get('/saved/')
            self.assertEqual(response['Content-Language'], locale)
            self.assertEqual(response['Cache-Control'], 'private, no-store')

    def test_explicit_language_overrides_account_and_cookie(self):
        user = User.objects.create_user(username='language-priority')
        InterfacePreference.objects.create(user=user, language='de')
        self.client.cookies['tkzone_language'] = 'pt-PT'
        self.client.force_login(user)
        self.assertEqual(self.client.get('/')['Content-Language'], 'de')
        self.assertEqual(self.client.get('/?lang=it')['Content-Language'], 'it')
        self.assertEqual(InterfacePreference.objects.get(user=user).language, 'it')

    def test_language_form_preserves_combined_and_repeated_filters(self):
        query = '?lang=de&q=painting&age_group=9-12&language=en&price=free&area=Estrela&category=Arts&tag=a&tag=b'
        response = self.client.get('/discover/activities/' + query)
        picker = LanguagePicker()
        picker.feed(response.content.decode())
        expected = parse_qs(query[1:])
        for name, values in expected.items():
            if name != 'lang':
                self.assertEqual([v for k, v in picker.hidden if k == name], values)
        self.assertNotIn('lang', [name for name, value in picker.hidden])

    def test_server_translates_accessible_labels_but_preserves_user_content(self):
        html = '<h1>Home</h1><input placeholder="Search activities" aria-label="Choose language"><p data-user-content>Home</p><script>Home</script>'
        for locale in ('de', 'it'):
            result = localize_html(html, lambda value: text(value, locale))
            self.assertIn(f'<h1>{catalog(locale)["Home"]}</h1>', result)
            self.assertIn(f'placeholder="{catalog(locale)["Search activities"]}"', result)
            self.assertIn('<p data-user-content>Home</p>', result)
            self.assertIn('<script>Home</script>', result)

    def test_dynamic_messages_and_form_labels(self):
        from .forms import SessionForm
        for locale in ('de', 'it'):
            with translation.override(locale):
                self.assertEqual(SessionForm().fields['child_capacity'].label, catalog(locale)['Maximum children (leave empty for unlimited)'])
                self.assertEqual(text('Images must be 3 MB or smaller.'), catalog(locale)['Images must be {value0} MB or smaller.'].format(value0=3))
                self.assertEqual(text('Ticket Approved'), catalog(locale)['Ticket {value0}'].format(value0=catalog(locale)['Approved']))

    def test_switching_back_preserves_existing_languages(self):
        self.client.get('/?lang=de')
        self.client.get('/?lang=it')
        for locale in ('en', 'pt-PT', 'fr', 'tr'):
            response = self.client.get('/about/', {'lang': locale})
            self.assertEqual(response['Content-Language'], locale)
            self.assertEqual(self.client.get('/schools/')['Content-Language'], locale)

    def test_new_public_homepage_copy_is_translated_in_every_non_english_language(self):
        keys = [
            'Big discoveries for little explorers.',
            'Discover children’s activities and find schools for your family in Lisbon.',
            'Find schools', 'Explore their interests', 'Find their next adventure',
            'Choose an age group and an interest. We’ll show the activities that fit your filters.',
            'A school that fits your family', 'Explore schools',
            'Find activities by age, interest, location and schedule.',
            'View up to three school profiles side by side, with missing information clearly shown.',
            'Keep activities and schools in separate lists, on your device or in your account.',
        ]
        for locale in ACTIVE_LOCALES:
            if locale == 'en':
                continue
            response = self.client.get('/', {'lang': locale})
            for key in keys:
                with self.subTest(locale=locale, key=key):
                    self.assertNotEqual(catalog(locale)[key], key)
                    self.assertContains(response, catalog(locale)[key])
