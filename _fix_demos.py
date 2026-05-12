import re, xml.etree.ElementTree as ET

with open('仿真实验七 智能窗.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Clean XML for Board A (validated below)
demoA = '<xml xmlns="https://developers.google.com/blockly/xml"><block type="on_program_start_a" x="20" y="20"><statement name="DO"><block type="wifi_connect_a"><field name="SSID">IoT-Network</field><field name="PASS">12345678</field><next><block type="mqtt_connect_a"><field name="BROKER">mqtt://broker.local</field><next><block type="mqtt_subscribe_a"><field name="TOPIC">window/mode</field><next><block type="mqtt_subscribe_a"><field name="TOPIC">window/command</field></block></next></block></next></block></next></block></statement></block><block type="on_temp_update" x="20" y="200"><statement name="DO"><block type="lcd_print_a"><value name="TEXT"><block type="get_temperature"></block></value><next><block type="mqtt_publish_a"><field name="TOPIC">sensor/temperature</field><value name="PAYLOAD"><block type="get_temperature"></block></value><next><block type="controls_if"><mutation else="1"></mutation><value name="IF0"><block type="logic_compare"><field name="OP">GT</field><value name="A"><block type="get_temperature"></block></value><value name="B"><block type="math_number"><field name="NUM">30</field></block></value></block></value><statement name="DO0"><block type="servo_set"><field name="ANGLE">90</field><next><block type="lcd_print_a"><value name="TEXT"><shadow type="text"><field name="TEXT">温度过高,开窗</field></shadow></value></block></next></block></statement><statement name="ELSE"><block type="servo_set"><field name="ANGLE">0</field><next><block type="lcd_print_a"><value name="TEXT"><shadow type="text"><field name="TEXT">温度正常,关窗</field></shadow></value></block></next></block></statement></block></next></block></next></block></statement></block><block type="on_mqtt_message_a" x="20" y="420"><statement name="DO"><block type="controls_if"><mutation elseif="1"></mutation><value name="IF0"><block type="text_equals"><value name="A"><block type="mqtt_topic_a"></block></value><value name="B"><shadow type="text"><field name="TEXT">window/mode</field></shadow></value></block></value><statement name="DO0"><block type="lcd_print_a"><value name="TEXT"><block type="mqtt_payload_a"></block></value></block></statement><value name="IF1"><block type="text_equals"><value name="A"><block type="mqtt_topic_a"></block></value><value name="B"><shadow type="text"><field name="TEXT">window/command</field></shadow></value></block></value><statement name="DO1"><block type="controls_if"><mutation else="1"></mutation><value name="IF0"><block type="text_equals"><value name="A"><block type="mqtt_payload_a"></block></value><value name="B"><shadow type="text"><field name="TEXT">open</field></shadow></value></block></value><statement name="DO0"><block type="servo_set"><field name="ANGLE">90</field><next><block type="lcd_print_a"><value name="TEXT"><shadow type="text"><field name="TEXT">收到开窗指令</field></shadow></value></block></next></block></statement><statement name="ELSE"><block type="servo_set"><field name="ANGLE">0</field><next><block type="lcd_print_a"><value name="TEXT"><shadow type="text"><field name="TEXT">收到关窗指令</field></shadow></value></block></next></block></statement></block></statement></block></statement></block></xml>'

# Clean XML for Board B
demoB = '<xml xmlns="https://developers.google.com/blockly/xml"><block type="on_program_start_b" x="20" y="20"><statement name="DO"><block type="wifi_connect_b"><field name="SSID">IoT-Network</field><field name="PASS">12345678</field><next><block type="mqtt_connect_b"><field name="BROKER">mqtt://broker.local</field><next><block type="mqtt_subscribe_b"><field name="TOPIC">sensor/temperature</field></block></next></block></next></block></statement></block><block type="on_button_press" x="20" y="180"><statement name="DO"><block type="lcd_print_b"><value name="TEXT"><block type="text_join"><mutation items="2"></mutation><value name="ADD0"><block type="text"><field name="TEXT">按钮:</field></block></value><value name="ADD1"><block type="get_button"></block></value></block></value><next><block type="controls_if"><mutation elseif="2" else="1"></mutation><value name="IF0"><block type="text_equals"><value name="A"><block type="get_button"></block></value><value name="B"><shadow type="text"><field name="TEXT">manual</field></shadow></value></block></value><statement name="DO0"><block type="mqtt_publish_b"><field name="TOPIC">window/mode</field><value name="PAYLOAD"><shadow type="text"><field name="TEXT">manual</field></shadow></value><next><block type="lcd_print_b"><value name="TEXT"><shadow type="text"><field name="TEXT">已切换:手动模式</field></shadow></value></block></next></block></statement><value name="IF1"><block type="text_equals"><value name="A"><block type="get_button"></block></value><value name="B"><shadow type="text"><field name="TEXT">auto</field></shadow></value></block></value><statement name="DO1"><block type="mqtt_publish_b"><field name="TOPIC">window/mode</field><value name="PAYLOAD"><shadow type="text"><field name="TEXT">auto</field></shadow></value><next><block type="lcd_print_b"><value name="TEXT"><shadow type="text"><field name="TEXT">已切换:自动模式</field></shadow></value></block></next></block></statement><value name="IF2"><block type="text_equals"><value name="A"><block type="get_button"></block></value><value name="B"><shadow type="text"><field name="TEXT">open</field></shadow></value></block></value><statement name="DO2"><block type="mqtt_publish_b"><field name="TOPIC">window/command</field><value name="PAYLOAD"><shadow type="text"><field name="TEXT">open</field></shadow></value><next><block type="lcd_print_b"><value name="TEXT"><shadow type="text"><field name="TEXT">已发送开窗指令</field></shadow></value></block></next></block></statement><statement name="ELSE"><block type="mqtt_publish_b"><field name="TOPIC">window/command</field><value name="PAYLOAD"><shadow type="text"><field name="TEXT">close</field></shadow></value><next><block type="lcd_print_b"><value name="TEXT"><shadow type="text"><field name="TEXT">已发送关窗指令</field></shadow></value></block></next></block></statement></block></next></block></statement></block><block type="on_mqtt_message_b" x="20" y="420"><statement name="DO"><block type="controls_if"><mutation else="0"></mutation><value name="IF0"><block type="text_equals"><value name="A"><block type="mqtt_topic_b"></block></value><value name="B"><shadow type="text"><field name="TEXT">sensor/temperature</field></shadow></value></block></value><statement name="DO0"><block type="lcd_print_b"><value name="TEXT"><block type="text_join"><mutation items="2"></mutation><value name="ADD0"><block type="text"><field name="TEXT">温度:</field></block></value><value name="ADD1"><block type="mqtt_payload_b"></block></value></block></value></block></statement></block></statement></block></xml>'

# Validate
for name, xml in [('A', demoA), ('B', demoB)]:
    try:
        ET.fromstring(xml)
        print(f'Demo{name}: XML VALID')
    except ET.ParseError as e:
        print(f'Demo{name}: XML ERROR: {e}')
        raise SystemExit(1)

# Replace in HTML
old_a_start = html.find('function loadDemoA() {')
old_b_start = html.find('function loadDemoB() {')
old_end = html.find('function loadDemoToWorkspace(xml)')

new_a = 'function loadDemoA() {\n    var xml = ' + repr(demoA) + ';\n    Blockly.Xml.domToWorkspace(Blockly.utils.xml.textToDom(xml), blocklyWorkspace);\n}\n\n'
new_b = 'function loadDemoB() {\n    var xml = ' + repr(demoB) + ';\n    Blockly.Xml.domToWorkspace(Blockly.utils.xml.textToDom(xml), blocklyWorkspace);\n}\n\n'

html = html[:old_a_start] + new_a + new_b + html[old_end:]
with open('仿真实验七 智能窗.html', 'w', encoding='utf-8') as f:
    f.write(html)
print('Demos replaced successfully')

# Verify JS
import subprocess, os
m = re.search(r'<script>(.*?)</script>', html, re.DOTALL)
js = m.group(1)
with open('_chk7.js', 'w', encoding='utf-8') as f: f.write(js)
r = subprocess.run(['node', '--check', '_chk7.js'], capture_output=True)
os.unlink('_chk7.js')
print('JS:', 'OK' if r.returncode == 0 else 'ERR: ' + r.stderr.decode('utf-8','replace')[:200])
