# Make only the voice (+ word timings) for one text: python pipeline/voice_only.py NAME "text..."
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_short as M
name, text = sys.argv[1], sys.argv[2]
os.makedirs('out/voice', exist_ok=True)
raw = 'out/voice/%s_raw.wav' % name
words = M.tts(text, raw)
json.dump(words, open('out/voice/%s_words_raw.json' % name, 'w'))
fast = 'out/voice/%s_voice.wav' % name
words = M.speed_up(raw, fast, words, M.SPEED)
json.dump(words, open('out/voice/%s_words.json' % name, 'w'))
print('VOICE OK', name, len(words), 'words', '%.1fs' % words[-1][2])
