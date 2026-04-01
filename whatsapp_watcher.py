import time
import logging
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
VAULT_PATH = r'C:\Users\Bhatii Sb\AI_Employee_Gold'
SESSION_PATH = r'C:\Users\Bhatii Sb\AI_Employee_Gold\whatsapp_session'
KEYWORDS = ['urgent', 'asap', 'invoice', 'payment', 'help', 'price', 'pricing']
def create_action_file(text, contact):
    needs_action = Path(VAULT_PATH) / 'Needs_Action'
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    content = f'''---
type: whatsapp
from: {contact}
received: {datetime.now().isoformat()}
priority: high
status: pending
---
## WhatsApp Message
{text}
## Suggested Actions
- [ ] Reply to contact
- [ ] Create invoice if needed
- [ ] Follow up if payment related
'''
    filepath = needs_action / f'WHATSAPP_{timestamp}.md'
    filepath.write_text(content, encoding='utf-8')
    logging.info(f'WhatsApp message saved from: {contact}')
    return filepath
def run_watcher():
    logging.info('Starting WhatsApp Watcher...')
    Path(SESSION_PATH).mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            SESSION_PATH,
            headless=False,
            channel='chrome',
            args=['--disable-blink-features=AutomationControlled']
        )
        page = browser.new_page()
        page.goto('https://web.whatsapp.com')
        logging.info('WhatsApp Web khul gaya - QR code scan karo!')
        page.wait_for_selector('[data-testid="chat-list"]', timeout=120000)
        logging.info('WhatsApp connected!')
        while True:
            try:
                unread_chats = page.query_selector_all('[data-testid="cell-frame-container"]')
                for chat in unread_chats:
                    try:
                        badge = chat.query_selector('[data-testid="icon-unread-count"]')
                        if badge:
                            contact_el = chat.query_selector('[data-testid="cell-frame-title"]')
                            contact = contact_el.inner_text() if contact_el else 'Unknown'
                            preview_el = chat.query_selector('[data-testid="last-msg-status"] + span')
                            text = preview_el.inner_text().lower() if preview_el else ''
                            if any(kw in text for kw in KEYWORDS):
                                create_action_file(text, contact)
                    except:
                        pass
                time.sleep(30)
            except Exception as e:
                logging.error(f'Error: {e}')
                time.sleep(30)
if __name__ == '__main__':
    run_watcher()
