"""Run explicitly: python manage.py test community.browser_german_italian --noinput."""
from datetime import timedelta

from django.contrib.auth.models import User
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings
from django.utils import timezone
from playwright.sync_api import sync_playwright, expect

from .localization import ACTIVE_LOCALES, catalog
from .models import Event, School, SchoolProfile


@override_settings(STORAGES={
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
})
class GermanItalianBrowserTests(StaticLiveServerTestCase):
    def setUp(self):
        staff = User.objects.create_user('isolated-language-browser')
        school = School.objects.create(name='Isolated language school', invite_code_hash='not-public')
        start = timezone.now() + timedelta(days=10)
        self.event = Event.objects.create(
            school=school, created_by=staff, published_by=staff, visibility='public', status='published',
            title='Isolated painting workshop', description='A fictional fixture for language checks.',
            category='Arts', venue='Test studio', area='Estrela', start_at=start,
            end_at=start + timedelta(hours=2), min_age=9, max_age=12, languages='en', price_amount=0,
            activity_environment='outdoor',
        )
        SchoolProfile.objects.create(
            name='Isolated source school', slug='isolated-language-school',
            source_name='Isolated test source', last_checked=timezone.now().date(),
            is_published=True, languages='en', stages='primary', min_age=6, max_age=12,
        )

    def test_mobile_and_desktop_switch_filter_save_and_navigate(self):
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
            for locale in ('de', 'it'):
                with self.subTest(locale=locale):
                    context = browser.new_context(viewport={'width': 390, 'height': 844}, reduced_motion='reduce')
                    # No real AI, font, analytics or other external requests in this test.
                    context.route('**/*', lambda route: route.continue_() if route.request.url.startswith(self.live_server_url) else route.abort())
                    page = context.new_page()
                    errors = []
                    page.on('pageerror', lambda error: errors.append(str(error)))
                    page.goto(self.live_server_url + '/discover/activities/?q=painting&price=free&language=en')
                    picker = page.locator('#interface-language')
                    picker.select_option(locale)
                    page.wait_for_url('**/*lang=' + locale + '*')
                    page.wait_for_load_state('load')
                    expect(page.locator('html')).to_have_attribute('lang', locale)
                    expect(page.get_by_label(catalog(locale)['Search activities'], exact=True)).to_have_value('painting')
                    expect(page.get_by_label(catalog(locale)['Price'], exact=True)).to_have_value('free')
                    expect(page.get_by_label(catalog(locale)['Activity language'], exact=True)).to_have_value('en')
                    page.get_by_label(catalog(locale)['Age group'], exact=True).select_option('9-12')
                    page.get_by_role('button', name=catalog(locale)['Apply filters'], exact=True).click()
                    page.wait_for_load_state('load')
                    expect(page.locator('#activity-result-count')).to_have_text('1')
                    save = page.locator('[data-save-activity]')
                    self.assertEqual(errors, [], 'Browser script errors before saving')
                    save.click()
                    self.assertEqual(errors, [], 'Browser script errors after saving')
                    expect(save).to_have_attribute('aria-pressed', 'true')
                    self.assertFalse(page.evaluate('document.documentElement.scrollWidth > innerWidth'))
                    page.screenshot(path=f'/tmp/tkzone-{locale}-activities-mobile.png', full_page=True)
                    page.locator('#activity-results h3 a').click()
                    expect(page.locator('h1')).to_contain_text(self.event.title)
                    expect(page.locator('html')).to_have_attribute('lang', locale)
                    page.goto(self.live_server_url + '/saved/')
                    expect(page.get_by_role('heading', name=self.event.title, exact=True)).to_be_visible()
                    page.reload()
                    expect(page.get_by_role('heading', name=self.event.title, exact=True)).to_be_visible()
                    expect(page.locator('html')).to_have_attribute('lang', locale)
                    page.goto(self.live_server_url + '/schools/')
                    expect(page.get_by_role('heading', name='Isolated source school', exact=True)).to_be_visible()
                    page.goto(self.live_server_url + '/accounts/login/')
                    expect(page.locator('html')).to_have_attribute('lang', locale)
                    expect(page.get_by_label(catalog(locale)['Password'] + ':', exact=True)).to_be_visible()
                    page.set_viewport_size({'width': 1440, 'height': 1000})
                    page.goto(self.live_server_url + '/')
                    expect(page.locator('h1')).to_contain_text(catalog(locale)['Big discoveries for little explorers.'])
                    self.assertFalse(page.evaluate('document.documentElement.scrollWidth > innerWidth'))
                    page.screenshot(path=f'/tmp/tkzone-{locale}-home-desktop.png', full_page=True)
                    page.locator('#interface-language').select_option('en')
                    page.wait_for_url('**/*lang=en*')
                    page.wait_for_load_state('load')
                    expect(page.locator('html')).to_have_attribute('lang', 'en')
                    context.close()
            browser.close()

    def test_browser_dictionary_dynamic_messages_and_demo_navigation(self):
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
            for locale in ('de', 'it'):
                with self.subTest(locale=locale):
                    context = browser.new_context(viewport={'width': 1440, 'height': 1000})
                    context.route('**/*', lambda route: route.continue_() if route.request.url.startswith(self.live_server_url) else route.abort())
                    page = context.new_page()
                    page.goto(self.live_server_url + '/demo/?lang=' + locale)
                    expect(page.locator('#demo-app h1')).to_be_visible()
                    self.assertEqual(page.evaluate('window.TKZoneI18n.text("Images must be 3 MB or smaller.")'), catalog(locale)['Images must be {value0} MB or smaller.'].format(value0=3))
                    self.assertEqual(page.evaluate('window.TKZoneI18n.locale'), 'de-DE' if locale == 'de' else 'it-IT')
                    # The shared browser dictionary translates new interactive UI text too.
                    page.evaluate('''() => {
                        const p = document.createElement('p'); p.id = 'language-dynamic-check';
                        p.textContent = 'Save changes'; document.body.append(p);
                        const user = document.createElement('p'); user.id = 'language-user-check';
                        user.dataset.userContent = ''; user.textContent = 'Home'; document.body.append(user);
                    }''')
                    expect(page.locator('#language-dynamic-check')).to_have_text(catalog(locale)['Save changes'])
                    expect(page.locator('#language-user-check')).to_have_text('Home')
                    next_locale = 'it' if locale == 'de' else 'de'
                    page.locator('#language').select_option(next_locale)
                    page.wait_for_url('**/*lang=' + next_locale + '*')
                    page.wait_for_load_state('load')
                    expect(page.locator('html')).to_have_attribute('lang', next_locale)
                    expect(page.get_by_role('button', name=catalog(next_locale)['✦ Ask TK'], exact=True)).to_be_visible()
                    self.assertEqual(page.evaluate('window.TKZoneI18n.locale'), 'it-IT' if next_locale == 'it' else 'de-DE')
                    page.get_by_role('link', name=catalog(next_locale)['Activities'], exact=True).first.click()
                    expect(page.locator('html')).to_have_attribute('lang', next_locale)
                    expect(page.locator('#activity-result-count')).to_have_text('1')
                    context.close()
            browser.close()

    def test_public_page_headings_for_every_language_on_mobile(self):
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
            for locale in ACTIVE_LOCALES:
                with self.subTest(locale=locale):
                    context = browser.new_context(viewport={'width': 390, 'height': 844})
                    context.route('**/*', lambda route: route.continue_() if route.request.url.startswith(self.live_server_url) else route.abort())
                    page = context.new_page()
                    for path, key in [('/', 'Big discoveries for little explorers.'), ('/discover/activities/', 'Make room for a little adventure.'), ('/schools/', 'A place to learn. A place to belong.'), ('/saved/', 'Saved')]:
                        page.goto(self.live_server_url + path + '?lang=' + locale)
                        expect(page.locator('html')).to_have_attribute('lang', locale)
                        expect(page.locator('h1')).to_have_text(catalog(locale)[key])
                        self.assertFalse(page.evaluate('document.documentElement.scrollWidth > innerWidth + 1'), (locale, path))
                    context.close()
            browser.close()
