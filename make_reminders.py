"""Create daily 3pm workout + 8pm water/protein reminders in Apple Reminders (list "Mar 15 Plan")."""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
plan = json.load(open(os.path.join(HERE, 'reminders_plan.json')))
only = sys.argv[1:]  # optional: limit to these dates (testing)
APP = 'https://5starnic10.github.io/march15-tracker/'

WATER_LINES = [
    "Goal: finish your Owala AND your Stanley (80 oz) and hit 95 g protein. Where are you at?",
    "Water and protein check. Log them now before you forget.",
    "Is your Stanley done yet? Short on protein? Have Greek yogurt, eggs or a shake.",
    "Puffy face fix: water up, salt down. Log today's numbers.",
]

def esc(t):
    return t.replace('\\', '\\\\').replace('"', '\\"')

def make(date, hour, name, body):
    y, m, d = map(int, date.split('-'))
    return f'''
set dt to current date
set day of dt to 1
set year of dt to {y}
set month of dt to {m}
set day of dt to {d}
set time of dt to {hour * 3600}
tell application "Reminders" to make new reminder at end of list "Mar 15 Plan" with properties {{name:"{esc(name)}", body:"{esc(body)}", due date:dt, remind me date:dt}}
'''

lines = ['tell application "Reminders"',
         'if not (exists list "Mar 15 Plan") then make new list with properties {name:"Mar 15 Plan"}',
         'end tell']
for i, p in enumerate(plan):
    if only and p['date'] not in only:
        continue
    short = p['dow'][:3]
    if p['rest']:
        name = f"😌 {short}: {p['title']}"
    else:
        name = f"💪 {short}: {p['title']}"
    body = p['quote'] + "\n\n" + (p['sub'] + "\n" if p['sub'] else '') + "\n".join("• " + x for x in p['items']) + f"\n\nCheck it off in the app: {APP}"
    lines.append(make(p['date'], 15, name, body))
    lines.append(make(p['date'], 20, "💧 Log water + protein", WATER_LINES[i % len(WATER_LINES)] + f"\n{APP}"))

script = '\n'.join(lines)
r = subprocess.run(['osascript', '-'], input=script, text=True, capture_output=True)
print('rc', r.returncode, r.stderr[:500])
