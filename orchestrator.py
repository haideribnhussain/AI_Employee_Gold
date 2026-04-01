import os
import time
import subprocess
import logging
from pathlib import Path
from datetime import datetime
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(r'C:\Users\Bhatii Sb\AI_Employee_Gold\Logs\orchestrator.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
VAULT_PATH = Path(r'C:\Users\Bhatii Sb\AI_Employee_Gold')
PROCESSES = {}
def start_process(name, script):
    logging.info(f'Starting {name}...')
    proc = subprocess.Popen(
        ['uv', 'run', script],
        cwd=str(VAULT_PATH),
        creationflags=subprocess.CREATE_NEW_CONSOLE
    )
    PROCESSES[name] = proc
    logging.info(f'{name} started! PID: {proc.pid}')
    return proc
def check_processes():
    for name, proc in PROCESSES.items():
        if proc.poll() is not None:
            logging.warning(f'{name} band ho gaya! Restart ho raha hai...')
            script = name.replace(' ', '_').lower() + '.py'
            start_process(name, script)
def process_approved_files():
    approved = VAULT_PATH / 'Approved'
    done = VAULT_PATH / 'Done'
    for file in approved.glob('*.md'):
        logging.info(f'Approved file mili: {file.name}')
        file.rename(done / file.name)
        logging.info(f'{file.name} Done mein move ho gaya!')
def update_dashboard():
    needs_action = list((VAULT_PATH / 'Needs_Action').glob('*.md'))
    pending = list((VAULT_PATH / 'Pending_Approval').glob('*.md'))
    done = list((VAULT_PATH / 'Done').glob('*.md'))
    dashboard = VAULT_PATH / 'Dashboard.md'
    content = f'''# AI Employee Dashboard
## Status
- **Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}
- **System Status:** Online
## Pending Actions
- Needs Action: {len(needs_action)} files
- Pending Approval: {len(pending)} files
- Done: {len(done)} files
## Active Watchers
- Gmail Watcher: Running
- WhatsApp Watcher: Running
- File System Watcher: Running
## Recent Activity
- {datetime.now().strftime('%Y-%m-%d %H:%M')} System running normally
'''
    dashboard.write_text(content, encoding='utf-8')
def main():
    logging.info('=== AI Employee Gold Orchestrator Start ===')
    # Start all watchers
    start_process('gmail_watcher', 'gmail_watcher.py')
    time.sleep(3)
    start_process('filesystem_watcher', 'filesystem_watcher.py')
    time.sleep(3)
    logging.info('Sab watchers start ho gaye!')
    logging.info('Orchestrator chal raha hai...')
    while True:
        try:
            check_processes()
            process_approved_files()
            update_dashboard()
            logging.info('Dashboard updated!')
        except Exception as e:
            logging.error(f'Error: {e}')
        time.sleep(60)
if __name__ == '__main__':
    main()
