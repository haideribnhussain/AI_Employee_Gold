import os
import time
import logging
from pathlib import Path
from datetime import datetime
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
VAULT_PATH = r'C:\Users\Bhatii Sb\AI_Employee_Gold'
CREDENTIALS_PATH = r'C:\Users\Bhatii Sb\AI_Employee_Gold\credentials.json'
TOKEN_PATH = r'C:\Users\Bhatii Sb\AI_Employee_Gold\token.json'
def get_gmail_service():
    creds = None
    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_PATH, 'w') as token:
            token.write(creds.to_json())
    return build('gmail', 'v1', credentials=creds)
def create_action_file(message, service):
    needs_action = Path(VAULT_PATH) / 'Needs_Action'
    msg = service.users().messages().get(
        userId='me', id=message['id'], format='full'
    ).execute()
    headers = {h['name']: h['value'] for h in msg['payload']['headers']}
    content = f'''---
type: email
from: {headers.get('From', 'Unknown')}
subject: {headers.get('Subject', 'No Subject')}
received: {datetime.now().isoformat()}
priority: high
status: pending
---
## Email Content
{msg.get('snippet', '')}
## Suggested Actions
- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Archive after processing
'''
    filepath = needs_action / f'EMAIL_{message["id"]}.md'
    filepath.write_text(content, encoding='utf-8')
    logging.info(f'New email saved: {headers.get("Subject", "No Subject")}')
    return filepath
def run_watcher():
    logging.info('Starting Gmail Watcher...')
    service = get_gmail_service()
    processed_ids = set()
    while True:
        try:
            results = service.users().messages().list(
                userId='me', q='is:unread is:important', maxResults=10
            ).execute()
            messages = results.get('messages', [])
            new_messages = [m for m in messages if m['id'] not in processed_ids]
            for message in new_messages:
                create_action_file(message, service)
                processed_ids.add(message['id'])
            if new_messages:
                logging.info(f'{len(new_messages)} new emails processed')
            else:
                logging.info('No new emails')
        except Exception as e:
            logging.error(f'Error: {e}')
        time.sleep(120)
if __name__ == '__main__':
    run_watcher()
