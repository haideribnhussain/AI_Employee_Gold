import os
import time
import subprocess
import logging
from pathlib import Path
from datetime import datetime
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
VAULT_PATH = Path(r'C:\Users\Bhatii Sb\AI_Employee_Gold')
MAX_ITERATIONS = 10
def ralph_loop(task_prompt: str, completion_promise: str = 'TASK_COMPLETE'):
    logging.info(f'Ralph Loop shuru ho raha hai...')
    logging.info(f'Task: {task_prompt}')
    state_file = VAULT_PATH / 'In_Progress' / f'TASK_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'
    state_file.write_text(f'''---
status: in_progress
created: {datetime.now().isoformat()}
max_iterations: {MAX_ITERATIONS}
---
## Task
{task_prompt}
## Completion Promise
{completion_promise}
''', encoding='utf-8')
    for iteration in range(1, MAX_ITERATIONS + 1):
        logging.info(f'Iteration {iteration}/{MAX_ITERATIONS}')
        done_files = list((VAULT_PATH / 'Done').glob('*.md'))
        for f in done_files:
            if completion_promise in f.read_text(encoding='utf-8'):
                logging.info(f'Task complete! {completion_promise} mila!')
                state_file.rename(VAULT_PATH / 'Done' / state_file.name)
                return True
        logging.info(f'Task abhi complete nahi - iteration {iteration} chal rahi hai...')
        try:
            result = subprocess.run(
                ['uv', 'run', 'ceo_briefing.py'],
                cwd=str(VAULT_PATH),
                capture_output=True,
                text=True,
                timeout=120
            )
            logging.info(f'Output: {result.stdout.strip()}')
        except Exception as e:
            logging.error(f'Error: {e}')
        time.sleep(10)
    logging.warning(f'Max iterations ({MAX_ITERATIONS}) reach ho gayi - task incomplete!')
    state_file.rename(VAULT_PATH / 'Done' / f'INCOMPLETE_{state_file.name}')
    return False
if __name__ == '__main__':
    ralph_loop(
        task_prompt='Process all files in Needs_Action, generate CEO briefing, update Dashboard',
        completion_promise='TASK_COMPLETE'
    )
