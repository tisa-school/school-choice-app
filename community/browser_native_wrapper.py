"""Normal-browser regression and offline shell checks. Does not emulate native devices."""
from datetime import timedelta
from pathlib import Path
import re
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings
from django.contrib.auth.models import User
from django.utils import timezone
from playwright.sync_api import sync_playwright,expect
from .models import School,Event

@override_settings(STATICFILES_DIRS=[Path(__file__).resolve().parent.parent/'static',Path(__file__).resolve().parent.parent/'mobile-wrapper/mobile-shell'],STORAGES={'default':{'BACKEND':'django.core.files.storage.FileSystemStorage'},'staticfiles':{'BACKEND':'django.contrib.staticfiles.storage.StaticFilesStorage'}})
class WrapperBrowserTests(StaticLiveServerTestCase):
    def test_existing_web_login_search_save_and_logout(self):
        user=User.objects.create_user('wrapper@test.invalid',email='wrapper@test.invalid',password='TestWrapper!482')
        school=School.objects.create(name='Fictional wrapper school')
        event=Event.objects.create(school=school,created_by=user,published_by=user,title='Fictional wrapper workshop',description='Isolated test fixture.',category='Arts',venue='Test venue',visibility='public',status='published',start_at=timezone.now()+timedelta(days=5))
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':390,'height':844});page.set_default_timeout(12000)
            errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
            page.goto(self.live_server_url+'/accounts/login/')
            page.get_by_label('Email or username').fill('wrapper@test.invalid');page.locator('#id_password').fill('TestWrapper!482')
            page.get_by_role('button',name='Log In ✦',exact=True).click()
            page.goto(self.live_server_url+'/discover/activities/?q=Fictional%20wrapper%20workshop')
            expect(page.get_by_role('heading',name=event.title,exact=True)).to_be_visible()
            button=page.locator(f'[data-save-activity="{event.pk}"]');button.click();expect(button).to_have_attribute('aria-pressed','true')
            page.reload();expect(page.locator(f'[data-save-activity="{event.pk}"]')).to_have_attribute('aria-pressed','true')
            page.evaluate('TKZoneNative.tapFeedback()')
            self.assertFalse(page.evaluate('document.documentElement.classList.contains("is-native")'))
            self.assertTrue(page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
            page.goto(self.live_server_url+'/profile/');page.get_by_role('button',name=re.compile('Log out')).click()
            page.goto(self.live_server_url+'/profile/');page.wait_for_url('**/accounts/login/**')
            self.assertEqual(errors,[]);browser.close()
    def test_local_shell_offline_message_and_fixed_retry_destination(self):
        path=Path(__file__).resolve().parent.parent/'mobile-wrapper/mobile-shell/offline.html'
        self.assertTrue(path.exists())
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
            context=browser.new_context(viewport={'width':390,'height':844});page=context.new_page();page.goto(self.live_server_url+'/static/offline.html')
            expect(page.get_by_role('heading',name='No internet connection')).to_be_visible()
            context.set_offline(True);page.get_by_role('button',name='Retry connection ✦').click()
            expect(page.get_by_role('status')).to_contain_text('Still offline')
            context.set_offline(False)
            page.route('https://school-choice-app-hrvb.vercel.app/',lambda route:route.fulfill(body='<h1>Isolated retry destination test</h1>',content_type='text/html'))
            page.get_by_role('button',name='Retry connection ✦').click()
            page.wait_for_url('https://school-choice-app-hrvb.vercel.app/')
            expect(page.get_by_role('heading',name='Isolated retry destination test')).to_be_visible()
            browser.close()
