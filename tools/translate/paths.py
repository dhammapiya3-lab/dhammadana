"""작업 폴더 자리. 바꾸려면 환경 변수 SB(storybooks-src 받은 곳)·REV(storybooks-review 원본 그림 받은 곳)."""
import os, sys
SB = os.environ.get('SB', '/home/claude/sb')
REV = os.environ.get('REV', '/home/claude/rev')
sys.path.insert(0, os.path.join(SB, 'pipeline'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
