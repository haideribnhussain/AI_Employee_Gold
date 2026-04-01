from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path
from datetime import datetime
import shutil
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
class DropFolderHandler(FileSystemEventHandler):
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.logger = logging.getLogger(self.__class__.__name__)
    def on_created(self, event):
        if event.is_directory:
            return
        source = Path(event.src_path)
        if source.suffix == '.md':
            return
        dest = self.needs_action / f'FILE_{source.name}'
        shutil.copy2(source, dest)
        self.create_metadata(source, dest)
        self.logger.info(f'New file detected: {source.name}')
    def create_metadata(self, source: Path, dest: Path):
        meta_path = self.needs_action / f'FILE_{source.stem}.md'
        meta_path.write_text(f'''---
type: file_drop
original_name: {source.name}
size: {source.stat().st_size} bytes
received: {datetime.now().isoformat()}
status: pending
---
## New File Received
- **File:** {source.name}
- **Size:** {source.stat().st_size} bytes
- **Time:** {datetime.now().strftime('%Y-%m-%d %H:%M')}
## Suggested Actions
- [ ] Review file contents
- [ ] Process or forward as needed
- [ ] Move to /Done when complete
''', encoding='utf-8')
if __name__ == '__main__':
    import sys
    VAULT_PATH = r'C:\Users\Bhatii Sb\AI_Employee_Gold'
    WATCH_FOLDER = r'C:\Users\Bhatii Sb\AI_Employee_Gold\Active_Project'
    handler = DropFolderHandler(VAULT_PATH)
    observer = Observer()
    observer.schedule(handler, WATCH_FOLDER, recursive=False)
    observer.start()
    print('✅ File System Watcher chal raha hai...')
    print(f'📁 Watch folder: {WATCH_FOLDER}')
    print('Rokne ke liye Ctrl+C dabao')
    try:
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
