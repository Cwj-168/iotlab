#!/usr/bin/env python3
"""Complete Experiment 7 adaptation from Experiment 6 base"""
import re

with open('D:/myproject/仿真实验七 智能窗.html', 'r', encoding='utf-8-sig') as f:
    c = f.read()

# ============ COMPONENT DEFINITIONS ============
old_a = c.find('const COMP_DEFS_A = {')
old_b = c.find('const COMP_DEFS_B = {', old_a)
end_defs = c.find('// ==================== 全局状态', old_b)

new_defs = """const COMP_DEFS_A = {
    esp32: { name:'ESP32-A 传感端', cssClass:'comp-esp32', w:200, h:170, icon:'🎛️',
        pins:[{id:'esp32_3v3',label:'3.3V',x:0,y:20,side:'left'},{id:'esp32_gnd',label:'GND',x:0,y:50,side:'left'},{id:'esp32_gpio5',label:'GPIO5',x:0,y:80,side:'left'},{id:'esp32_gpio13',label:'GPIO13',x:200,y:40,side:'right'},{id:'esp32_gpio14',label:'GPIO14',x:200,y:70,side:'right'},{id:'esp32_gpio4',label:'GPIO4',x:200,y:100,side:'right'}]},
    dht22: { name:'DHT22温湿度', cssClass:'comp-dht22', w:180, h:200, icon:'🌡️',
        pins:[{id:'dht_sig',label:'SIG',x:0,y:50,side:'left'},{id:'dht_vcc',label:'VCC',x:180,y:35,side:'right'},{id:'dht_gnd',label:'GND',x:180,y:70,side:'right'}]},
    servo: { name:'舵机(智能窗)', cssClass:'comp-servo', w:140, h:130, icon:'🪟',
        pins:[{id:'srv_sig',label:'SIG',x:0,y:40,side:'left'},{id:'srv_vcc',label:'VCC',x:140,y:30,side:'right'},{id:'srv_gnd',label:'GND',x:140,y:60,side:'right'}]},
    lcd: { name:'LCD1602', cssClass:'comp-lcd', w:190, h:145, icon:'🖥️',
        pins:[{id:'lcd_gnd',label:'GND',x:0,y:24,side:'left'},{id:'lcd_vcc',label:'VCC',x:0,y:52,side:'left'},{id:'lcd_sda',label:'SDA',x:0,y:80,side:'left'},{id:'lcd_scl',label:'SCL',x:0,y:108,side:'left'}]},
};
const COMP_DEFS_B = {
    esp32b: { name:'ESP32-B 控制端', cssClass:'comp-esp32', w:200, h:170, icon:'🎛️',
        pins:[{id:'esp32b_3v3',label:'3.3V',x:0,y:20,side:'left'},{id:'esp32b_gnd',label:'GND',x:0,y:50,side:'left'},{id:'esp32b_gpio13',label:'GPIO13',x:200,y:40,side:'right'},{id:'esp32b_gpio14',label:'GPIO14',x:200,y:70,side:'right'}]},
    'btn-manual': { name:'手动按钮', cssClass:'comp-btn', w:90, h:80, icon:'🤖', gpio:'25',
        pins:[{id:'bm_sig',label:'SIG',x:30,y:80,side:'bottom'},{id:'bm_gnd',label:'GND',x:60,y:80,side:'bottom'}]},
    'btn-auto': { name:'自动按钮', cssClass:'comp-btn', w:90, h:80, icon:'🔄', gpio:'26',
        pins:[{id:'ba_sig',label:'SIG',x:30,y:80,side:'bottom'},{id:'ba_gnd',label:'GND',x:60,y:80,side:'bottom'}]},
    'btn-open': { name:'开窗按钮', cssClass:'comp-btn', w:90, h:80, icon:'🔓', gpio:'27',
        pins:[{id:'bo_sig',label:'SIG',x:30,y:80,side:'bottom'},{id:'bo_gnd',label:'GND',x:60,y:80,side:'bottom'}]},
    'btn-close': { name:'关窗按钮', cssClass:'comp-btn', w:90, h:80, icon:'🔒', gpio:'14',
        pins:[{id:'bc_sig',label:'SIG',x:30,y:80,side:'bottom'},{id:'bc_gnd',label:'GND',x:60,y:80,side:'bottom'}]},
    lcd: { name:'LCD1602', cssClass:'comp-lcd', w:190, h:145, icon:'🖥️',
        pins:[{id:'lcd_gnd',label:'GND',x:0,y:24,side:'left'},{id:'lcd_vcc',label:'VCC',x:0,y:52,side:'left'},{id:'lcd_sda',label:'SDA',x:0,y:80,side:'left'},{id:'lcd_scl',label:'SCL',x:0,y:108,side:'left'}]},
};
"""

c = c[:old_a] + new_defs + c[end_defs:]

# ============ SIMULATION STATE ============
c = c.replace('let temperature = 26, humidity = 60, threshold = 40;',
              'let temperature = 26, humidity = 60, windowAngle = 90, windowMode = "auto";')

# ============ SIMAPI ============
old_api = c.find('const simAPI_A = {')
old_api_end = c.find('function activeAPI()', old_api)
new_api = """const simAPI_A = {
    lcdPrint(text) { simA.lcdText = String(text); applySimVisuals(); updateCodeOutput(`[板A] LCD: "${text}"`); },
    lcdClear() { simA.lcdText = ''; applySimVisuals(); updateCodeOutput('[板A] LCD 清屏'); },
    async servoSet(angle) { windowAngle = angle; applySimVisuals(); updateCodeOutput(`[板A] 舵机→${angle}° ${angle===0?'关窗':'开窗'}`); },
    async wait(s) { updateCodeOutput(`[板A] 等待${s}秒...`); await sleep(s*1000); },
    getTemperature() { return temperature; },
    getHumidity() { return humidity; },
    mqttPublish(topic, payload) { mqttBroker.publish(topic, payload); updateCodeOutput(`[板A] MQTT发布→ ${topic}: ${payload}`); },
    mqttSubscribe(topic) { mqttBroker.subscribe(topic, 'esp32a'); updateCodeOutput(`[板A] MQTT订阅← ${topic}`); },
};
const simAPI_B = {
    lcdPrint(text) { simB.lcdText = String(text); applySimVisuals(); updateCodeOutput(`[板B] LCD: "${text}"`); },
    lcdClear() { simB.lcdText = ''; applySimVisuals(); updateCodeOutput('[板B] LCD 清屏'); },
    async wait(s) { updateCodeOutput(`[板B] 等待${s}秒...`); await sleep(s*1000); },
    getMqttTopic() { return mqttContext.topic; },
    getMqttPayload() { return mqttContext.payload; },
    mqttPublish(topic, payload) { mqttBroker.publish(topic, payload); updateCodeOutput(`[板B] MQTT发布→ ${topic}: ${payload}`); },
    mqttSubscribe(topic) { mqttBroker.subscribe(topic, 'esp32b'); updateCodeOutput(`[板B] MQTT订阅← ${topic}`); },
};
"""
c = c[:old_api] + new_api + c[old_api_end:]

# ============ BLOCKLY BLOCKS ============
old_blocks = c.find('const BLOCKS_A = [')
old_blocks_end = c.find('function registerBlocks', old_blocks)

new_blocks = """const BLOCKS_A = [
    { type:'on_temp_update', message0:'🌡 当温湿度数据更新时', message1:'%1', args1:[{type:'input_statement',name:'DO'}], colour:230 },
    { type:'get_temperature', message0:'当前温度 (°C)', output:'Number', colour:160 },
    { type:'get_humidity', message0:'当前湿度 (%)', output:'Number', colour:160 },
    { type:'mqtt_publish_a', message0:'📤 MQTT发布 主题%1 消息%2', args0:[{type:'field_input',name:'TOPIC',text:'sensor/temperature'},{type:'input_value',name:'PAYLOAD',check:['String','Number']}], previousStatement:null, nextStatement:null, colour:60 },
    { type:'mqtt_subscribe_a', message0:'📥 MQTT订阅 主题%1', args0:[{type:'field_input',name:'TOPIC',text:'window/command'}], previousStatement:null, nextStatement:null, colour:60 },
    { type:'servo_set', message0:'🪟 舵机角度 %1', args0:[{type:'field_number',name:'ANGLE',value:90,min:0,max:180}], previousStatement:null, nextStatement:null, colour:290 },
    { type:'lcd_print_a', message0:'🖥️ LCD 显示 %1', args0:[{type:'input_value',name:'TEXT',check:['String','Number']}], previousStatement:null, nextStatement:null, colour:200 },
    { type:'lcd_clear_a', message0:'🖥️ LCD 清屏', previousStatement:null, nextStatement:null, colour:200 },
    { type:'wait_sec_a', message0:'⏱ 等待 %1 秒', args0:[{type:'field_number',name:'DURATION',value:1,min:0.1,max:10,precision:0.1}], previousStatement:null, nextStatement:null, colour:330 },
];
const BLOCKS_B = [
    { type:'on_button_press', message0:'🔘 当按钮被按下时', message1:'%1', args1:[{type:'input_statement',name:'DO'}], colour:230 },
    { type:'get_button', message0:'按下的按钮', output:'String', colour:160 },
    { type:'mqtt_publish_b', message0:'📤 MQTT发布 主题%1 消息%2', args0:[{type:'field_input',name:'TOPIC',text:'window/command'},{type:'input_value',name:'PAYLOAD',check:['String','Number']}], previousStatement:null, nextStatement:null, colour:60 },
    { type:'mqtt_subscribe_b', message0:'📥 MQTT订阅 主题%1', args0:[{type:'field_input',name:'TOPIC',text:'sensor/temperature'}], previousStatement:null, nextStatement:null, colour:60 },
    { type:'lcd_print_b', message0:'🖥️ LCD 显示 %1', args0:[{type:'input_value',name:'TEXT',check:['String','Number']}], previousStatement:null, nextStatement:null, colour:200 },
    { type:'lcd_clear_b', message0:'🖥️ LCD 清屏', previousStatement:null, nextStatement:null, colour:200 },
    { type:'wait_sec_b', message0:'⏱ 等待 %1 秒', args0:[{type:'field_number',name:'DURATION',value:1,min:0.1,max:10,precision:0.1}], previousStatement:null, nextStatement:null, colour:330 },
];
"""
c = c[:old_blocks] + new_blocks + c[old_blocks_end:]

# ============ CODE GENERATORS ============
old_cg_start = c.find("Blockly.JavaScript['on_temp_update']")
old_cg_end = c.find('// ---- 工具箱', old_cg_start)

new_cg = """Blockly.JavaScript['on_temp_update'] = function(b) { return '// --- 温湿度更新事件 ---\\n' + Blockly.JavaScript.statementToCode(b,'DO'); };
Blockly.JavaScript['get_temperature'] = function(b) { return ['simAPI_A.getTemperature()', Blockly.JavaScript.ORDER_FUNCTION_CALL]; };
Blockly.JavaScript['get_humidity'] = function(b) { return ['simAPI_A.getHumidity()', Blockly.JavaScript.ORDER_FUNCTION_CALL]; };
Blockly.JavaScript['mqtt_publish_a'] = function(b) { const t = b.getFieldValue('TOPIC')||'sensor/temperature'; const p = Blockly.JavaScript.valueToCode(b,'PAYLOAD',Blockly.JavaScript.ORDER_NONE)||\"''\"; return `simAPI_A.mqttPublish('${t}', ${p});\\n`; };
Blockly.JavaScript['mqtt_subscribe_a'] = function(b) { return `simAPI_A.mqttSubscribe('${b.getFieldValue('TOPIC')||'window/command'}');\\n`; };
Blockly.JavaScript['servo_set'] = function(b) { return `await simAPI_A.servoSet(${b.getFieldValue('ANGLE')||90});\\n`; };
Blockly.JavaScript['lcd_print_a'] = function(b) { const t = Blockly.JavaScript.valueToCode(b,'TEXT',Blockly.JavaScript.ORDER_NONE)||\"''\"; return 'simAPI_A.lcdPrint('+t+');\\n'; };
Blockly.JavaScript['lcd_clear_a'] = function(b) { return 'simAPI_A.lcdClear();\\n'; };
Blockly.JavaScript['wait_sec_a'] = function(b) { return 'await simAPI_A.wait('+b.getFieldValue('DURATION')+');\\n'; };
Blockly.JavaScript['on_button_press'] = function(b) { return '// --- 按钮按下事件 ---\\n' + Blockly.JavaScript.statementToCode(b,'DO'); };
Blockly.JavaScript['get_button'] = function(b) { return ['pressedButton', Blockly.JavaScript.ORDER_FUNCTION_CALL]; };
Blockly.JavaScript['mqtt_publish_b'] = function(b) { const t = b.getFieldValue('TOPIC')||'window/command'; const p = Blockly.JavaScript.valueToCode(b,'PAYLOAD',Blockly.JavaScript.ORDER_NONE)||\"''\"; return `simAPI_B.mqttPublish('${t}', ${p});\\n`; };
Blockly.JavaScript['mqtt_subscribe_b'] = function(b) { return `simAPI_B.mqttSubscribe('${b.getFieldValue('TOPIC')||'sensor/temperature'}');\\n`; };
Blockly.JavaScript['lcd_print_b'] = function(b) { const t = Blockly.JavaScript.valueToCode(b,'TEXT',Blockly.JavaScript.ORDER_NONE)||\"''\"; return 'simAPI_B.lcdPrint('+t+');\\n'; };
Blockly.JavaScript['lcd_clear_b'] = function(b) { return 'simAPI_B.lcdClear();\\n'; };
Blockly.JavaScript['wait_sec_b'] = function(b) { return 'await simAPI_B.wait('+b.getFieldValue('DURATION')+');\\n'; };
"""
c = c[:old_cg_start] + new_cg + c[old_cg_end:]

# ============ PRESET CIRCUIT & AUTO WIRE ============
old_pre = c.find('function presetCircuitForTab(tab) {')
old_pre_end = c.find('function autoWireCurrent() {', old_pre)
# Find the end of autoWireCurrent
old_aw_end = c.find('// ==================== 元件库拖入', old_pre_end)

new_pre_aw = """function presetCircuitForTab(tab) {
    var prev = currentTab;
    if (prev !== tab) switchTab(tab);
    clearAll();
    if (tab === 'A') {
        [{ type:'esp32', x:350, y:240 },{ type:'dht22', x:60, y:230 },
         { type:'servo', x:600, y:200 },{ type:'lcd', x:620, y:420 }].forEach(function(item){ createComponent(item.type, item.x, item.y); });
    } else {
        [{ type:'esp32b', x:380, y:240 },{ type:'btn-manual', x:50, y:400 },
         { type:'btn-auto', x:160, y:400 },{ type:'btn-open', x:270, y:400 },
         { type:'btn-close', x:380, y:400 },{ type:'lcd', x:650, y:430 }].forEach(function(item){ createComponent(item.type, item.x, item.y); });
    }
    setTimeout(function(){ var saved = currentTab; if (saved !== tab) switchTab(tab); autoWireCurrent(); if (saved !== tab) switchTab(saved); }, 200);
}
function autoWireCurrent() {
    var s = st();
    if (currentTab === 'A') {
        var esp = s.components.find(function(c){return c.type==='esp32';});
        var dht = s.components.find(function(c){return c.type==='dht22';});
        var srv = s.components.find(function(c){return c.type==='servo';});
        var lcd = s.components.find(function(c){return c.type==='lcd';});
        if (!esp) return;
        if (dht) { addWire(dht.id,'dht_sig',esp.id,'esp32_gpio5'); addWire(dht.id,'dht_vcc',esp.id,'esp32_3v3'); addWire(dht.id,'dht_gnd',esp.id,'esp32_gnd'); }
        if (srv) { addWire(srv.id,'srv_sig',esp.id,'esp32_gpio4'); addWire(srv.id,'srv_vcc',esp.id,'esp32_3v3'); addWire(srv.id,'srv_gnd',esp.id,'esp32_gnd'); }
        if (lcd) { addWire(lcd.id,'lcd_sda',esp.id,'esp32_gpio13'); addWire(lcd.id,'lcd_scl',esp.id,'esp32_gpio14'); addWire(lcd.id,'lcd_vcc',esp.id,'esp32_3v3'); addWire(lcd.id,'lcd_gnd',esp.id,'esp32_gnd'); }
    } else {
        var esp = s.components.find(function(c){return c.type==='esp32b';});
        var lcd = s.components.find(function(c){return c.type==='lcd';});
        if (!esp) return;
        if (lcd) { addWire(lcd.id,'lcd_sda',esp.id,'esp32b_gpio13'); addWire(lcd.id,'lcd_scl',esp.id,'esp32b_gpio14'); addWire(lcd.id,'lcd_vcc',esp.id,'esp32b_3v3'); addWire(lcd.id,'lcd_gnd',esp.id,'esp32b_gnd'); }
    }
}
"""

c = c[:old_pre] + new_pre_aw + c[old_aw_end:]

# ============ SIM VISUALS ============
c = c.replace("let temperature = 26, humidity = 60, windowAngle = 90, windowMode = \"auto\";",
              "let temperature = 26, humidity = 60, windowAngle = 90, windowMode = 'auto'; var pressedButton='';")

# Add servo visual update
old_vis = "if (c.type === 'buzzer') {"
new_vis = "if (c.type === 'servo') { var v = c.el.querySelector('.comp-visual'); if (v) { v.textContent = windowAngle === 0 ? '🪟 关' : '🪟 开'; c.el.style.boxShadow = windowAngle === 0 ? '0 0 10px rgba(231,76,60,.5)' : '0 0 10px rgba(46,204,113,.5)'; } }\n                    if (c.type === 'buzzer') {"
c = c.replace(old_vis, new_vis)

# Fix comp-visual for non-LED/buzzer types in applySimVisuals
old_badge = "if (simA.buzzer || simB.buzzer) {"
new_badge = "var badge = document.getElementById('simStatus');\n    badge.style.display = 'inline';\n    if (windowMode === 'auto') { badge.textContent = '🔄 自动模式'; badge.className = 'status-badge status-ok'; }\n    else if (windowAngle === 0) { badge.textContent = '🔒 窗户关闭'; badge.className = 'status-badge status-err'; }\n    else { badge.textContent = '🔓 窗户打开'; badge.className = 'status-badge status-ok'; }"
c = c.replace(old_badge, new_badge)

# Clean up old buzzer/LED sim state badges
c = re.sub(r'if \(simA\.buzzer \|\| simB\.buzzer\) \{.*?badge\.style\.display = .inline.;\s*\}', '', c, flags=re.DOTALL)

# ============ DEMO XML ============
old_demo_a = c.find('function loadDemoA() {')
old_demo_b = c.find('function loadDemoB() {', old_demo_a)
old_demo_end = c.find('// ==================== 运行程序', old_demo_b)

new_demos = """function loadDemoA() {
    var xml = '<xml xmlns=\"https://developers.google.com/blockly/xml\"><block type=\"on_temp_update\" x=\"20\" y=\"20\"><statement name=\"DO\"><block type=\"lcd_print_a\"><value name=\"TEXT\"><block type=\"text_join\"><mutation items=\"3\"></mutation><value name=\"ADD0\"><block type=\"text\"><field name=\"TEXT\">温度:</field></block></value><value name=\"ADD1\"><block type=\"get_temperature\"></block></value><value name=\"ADD2\"><block type=\"text\"><field name=\"TEXT\">°C</field></block></value></block></value><next><block type=\"mqtt_publish_a\"><field name=\"TOPIC\">sensor/temperature</field><value name=\"PAYLOAD\"><block type=\"get_temperature\"></block></value><next><block type=\"controls_if\"><mutation else=\"1\"></mutation><value name=\"IF0\"><block type=\"logic_compare\"><field name=\"OP\">GT</field><value name=\"A\"><block type=\"get_temperature\"></block></value><value name=\"B\"><block type=\"math_number\"><field name=\"NUM\">30</field></block></value></block></value><statement name=\"DO0\"><block type=\"servo_set\"><field name=\"ANGLE\">0</field><next><block type=\"lcd_print_a\"><value name=\"TEXT\"><shadow type=\"text\"><field name=\"TEXT\">温度过高,关窗</field></shadow></value></block></next></block></statement><statement name=\"ELSE\"><block type=\"servo_set\"><field name=\"ANGLE\">90</field><next><block type=\"lcd_print_a\"><value name=\"TEXT\"><shadow type=\"text\"><field name=\"TEXT\">温度正常,开窗</field></shadow></value></block></next></block></statement></block></next></block></next></block></statement></block></xml>';
    Blockly.Xml.domToWorkspace(Blockly.utils.xml.textToDom(xml), blocklyWorkspace);
}
function loadDemoB() {
    var xml = '<xml xmlns=\"https://developers.google.com/blockly/xml\"><block type=\"mqtt_subscribe_b\" x=\"20\" y=\"20\"><field name=\"TOPIC\">sensor/temperature</field></block><block type=\"on_button_press\" x=\"20\" y=\"120\"><statement name=\"DO\"><block type=\"controls_if\"><mutation elseif=\"2\" else=\"1\"></mutation><value name=\"IF0\"><block type=\"text_equals\"><value name=\"A\"><block type=\"get_button\"></block></value><value name=\"B\"><shadow type=\"text\"><field name=\"TEXT\">manual</field></shadow></value></block></value><statement name=\"DO0\"><block type=\"mqtt_publish_b\"><field name=\"TOPIC\">window/command</field><value name=\"PAYLOAD\"><shadow type=\"text\"><field name=\"TEXT\">manual</field></shadow></value><next><block type=\"lcd_print_b\"><value name=\"TEXT\"><shadow type=\"text\"><field name=\"TEXT\">已切换手动模式</field></shadow></value></block></next></block></statement><value name=\"IF1\"><block type=\"text_equals\"><value name=\"A\"><block type=\"get_button\"></block></value><value name=\"B\"><shadow type=\"text\"><field name=\"TEXT\">auto</field></shadow></value></block></value><statement name=\"DO1\"><block type=\"mqtt_publish_b\"><field name=\"TOPIC\">window/command</field><value name=\"PAYLOAD\"><shadow type=\"text\"><field name=\"TEXT\">auto</field></shadow></value><next><block type=\"lcd_print_b\"><value name=\"TEXT\"><shadow type=\"text\"><field name=\"TEXT\">已切换自动模式</field></shadow></value></block></next></block></statement><value name=\"IF2\"><block type=\"text_equals\"><value name=\"A\"><block type=\"get_button\"></block></value><value name=\"B\"><shadow type=\"text\"><field name=\"TEXT\">open</field></shadow></value></block></value><statement name=\"DO2\"><block type=\"mqtt_publish_b\"><field name=\"TOPIC\">window/command</field><value name=\"PAYLOAD\"><shadow type=\"text\"><field name=\"TEXT\">open</field></shadow></value><next><block type=\"lcd_print_b\"><value name=\"TEXT\"><shadow type=\"text\"><field name=\"TEXT\">已发送开窗指令</field></shadow></value></block></next></block></statement><statement name=\"ELSE\"><block type=\"mqtt_publish_b\"><field name=\"TOPIC\">window/command</field><value name=\"PAYLOAD\"><shadow type=\"text\"><field name=\"TEXT\">close</field></shadow></value><next><block type=\"lcd_print_b\"><value name=\"TEXT\"><shadow type=\"text\"><field name=\"TEXT\">已发送关窗指令</field></shadow></value></block></next></block></statement></block></statement></block></xml>';
    Blockly.Xml.domToWorkspace(Blockly.utils.xml.textToDom(xml), blocklyWorkspace);
}
"""

c = c[:old_demo_a] + new_demos + c[old_demo_end:]

# ============ MQTT TOPICS ============
c = c.replace("'sensor/temperature': { subscribers: ['esp32b'], messages: [] },\n            'sensor/humidity': { subscribers: ['esp32b'], messages: [] },\n            'alert/status': { subscribers: ['esp32b'], messages: [] }",
              "'sensor/temperature': { subscribers: ['esp32b'], messages: [] },\n            'window/command': { subscribers: ['esp32a'], messages: [] }")

c = c.replace("const preserved = ['sensor/temperature', 'sensor/humidity', 'alert/status'];",
              "const preserved = ['sensor/temperature', 'window/command'];")

# ============ BUTTON CLICK HANDLER ============
# Add button press simulation after the component click handler
btn_handler = """
// 按钮按下仿真：点击按钮元件触发积木事件
document.addEventListener('click', function(e) {
    var compEl = e.target.closest('.component'); if (!compEl) return;
    var type = compEl.getAttribute('data-type');
    if (!type || !type.startsWith('btn-')) return;
    if (e.target.closest('.pin')) return;
    e.preventDefault(); e.stopPropagation();
    var btnMap = {'btn-manual':'manual','btn-auto':'auto','btn-open':'open','btn-close':'close'};
    pressedButton = btnMap[type] || '';
    updateCodeOutput('[板B] 按钮按下: ' + pressedButton);
    compEl.classList.add('pressed');
    setTimeout(function(){ compEl.classList.remove('pressed'); }, 300);
    if (isRunning && currentTab === 'B' && blocklyWorkspace) {
        var code = Blockly.JavaScript.workspaceToCode(blocklyWorkspace);
        if (code.trim()) {
            try { eval('(async function(){\\n' + code + '\\n})()'); } catch(ex) { updateCodeOutput('[板B] 错误: '+ex.message); }
        }
    }
});
"""
# Insert after the context menu document click handler
ctx_handler = 'document.addEventListener(\'click\', (e) => {'
idx = c.find(ctx_handler)
if idx != -1:
    # Find the end of this handler
    end = c.find('\n\n', idx + len(ctx_handler))
    if end != -1:
        c = c[:end] + btn_handler + c[end:]

# ============ RUN FULL SIMULATION ============
old_run = c.find('async function runFullSimulation() {')
old_run_end = c.find('// ==================== 自动批改', old_run)

new_run = """async function runFullSimulation() {
    var btnRun = document.getElementById('btnRun');
    if (btnRun.classList.contains('running')) return;
    syncFromDhtSliders();
    updateCodeOutput('🌡 数据更新: 温度=' + temperature + '°C 湿度=' + humidity + '%');
    var dhtComp = state.A.components.find(function(c){return c.type==='dht22';});
    if (dhtComp) { dhtComp.el.style.boxShadow = '0 0 30px rgba(230,126,34,0.7)'; setTimeout(function(){ dhtComp.el.style.boxShadow = '0 3px 12px rgba(0,0,0,0.12)'; }, 500); }
    btnRun.classList.add('running'); btnRun.textContent = '⏳ 运行中...';
    var btnStop = document.getElementById('btnStop'); btnStop.style.display = '';
    isRunning = true;
    var prev = currentTab;
    // 1. 执行板A积木 (发布端)
    switchTab('A'); resetSim();
    var codeA = Blockly.JavaScript.workspaceToCode(blocklyWorkspace);
    if (codeA.trim()) { try { await eval('(async function() {\\n' + codeA + '\\n})()'); } catch(e) { updateCodeOutput('[板A] 错误: '+e.message); } }
    // 2. MQTT消息 → 板B
    var pendingMsgs = mqttBroker.getPendingMessages();
    if (pendingMsgs.length > 0) {
        switchTab('B');
        var codeB = Blockly.JavaScript.workspaceToCode(blocklyWorkspace);
        if (codeB.trim()) {
            for (var i = 0; i < pendingMsgs.length; i++) {
                var msg = pendingMsgs[i];
                mqttContext = { topic: msg.topic, payload: String(msg.payload) };
                mqttBroker.addLogEntry({ topic: msg.topic, payload: msg.payload, time: new Date().toLocaleTimeString(), dir: 'sub' });
                try { await eval('(async function() {\\n' + codeB + '\\n})()'); } catch(e) { updateCodeOutput('[板B] 错误: '+e.message); }
            }
        }
    }
    // 状态徽章
    var badge = document.getElementById('simStatus'); badge.style.display = 'inline';
    if (windowAngle === 0) { badge.textContent = '🔒 窗户关闭'; badge.className = 'status-badge status-err'; }
    else { badge.textContent = '🔓 窗户打开'; badge.className = 'status-badge status-ok'; }
    switchTab(prev); btnRun.classList.remove('running'); btnRun.textContent = '▶ 运行程序';
    btnStop.style.display = 'none'; isRunning = false;
    updateCodeOutput('✅ 程序执行完毕');
}
"""

c = c[:old_run] + new_run + c[old_run_end:]

# ============ GRADING ============
old_grading = c.find('// ==================== 自动批改')
old_grading_end = c.find('// ==================== 初始化', old_grading)

new_grading = """// ==================== 自动批改 ====================
var EXPECTED_COMPONENTS_A7 = ['esp32','dht22','servo','lcd'];
var EXPECTED_COMPONENTS_B7 = ['esp32b','btn-manual','btn-auto','btn-open','btn-close','lcd'];
var WIRE_GROUPS_A7 = [
    { name:'DHT22→ESP32-A', wires:['dht22:dht_sig→esp32:esp32_gpio5','dht22:dht_vcc→esp32:esp32_3v3','dht22:dht_gnd→esp32:esp32_gnd'], score:8 },
    { name:'舵机→ESP32-A',  wires:['servo:srv_sig→esp32:esp32_gpio4','servo:srv_vcc→esp32:esp32_3v3','servo:srv_gnd→esp32:esp32_gnd'], score:8 },
    { name:'LCD→ESP32-A',   wires:['lcd:lcd_sda→esp32:esp32_gpio13','lcd:lcd_scl→esp32:esp32_gpio14','lcd:lcd_vcc→esp32:esp32_3v3','lcd:lcd_gnd→esp32:esp32_gnd'], score:8 },
];
var WIRE_GROUPS_B7 = [
    { name:'LCD→ESP32-B', wires:['lcd:lcd_sda→esp32b:esp32b_gpio13','lcd:lcd_scl→esp32b:esp32b_gpio14','lcd:lcd_vcc→esp32b:esp32b_3v3','lcd:lcd_gnd→esp32b:esp32b_gnd'], score:10 },
];
function gradeCircuitV7(tab, expected, wireGroups, maxScore) {
    var s = state[tab]; var details = []; var score = 0;
    var compTypes = s.components.map(function(c){return c.type;});
    details.push({ group:'📦 元器件放置', items:[] });
    expected.forEach(function(type){
        if (compTypes.indexOf(type) !== -1) { details[0].items.push({ text:'✅ '+type+' 已放置', ok:true, pts:3 }); score += 3; }
        else { details[0].items.push({ text:'❌ '+type+' 未放置', ok:false, pts:0 }); }
    });
    details.push({ group:'🔗 引脚连线', items:[] });
    var studentWires = new Set();
    s.wires.forEach(function(w){
        var fc=s.components.find(function(c){return c.id===w.fromCompId;}), tc=s.components.find(function(c){return c.id===w.toCompId;});
        if(fc&&tc){ studentWires.add(fc.type+':'+w.fromPinId+'→'+tc.type+':'+w.toPinId); studentWires.add(tc.type+':'+w.toPinId+'→'+fc.type+':'+w.fromPinId); }
    });
    wireGroups.forEach(function(group){
        var matched = group.wires.some(function(w){return studentWires.has(w);});
        if (matched) { details[1].items.push({ text:'✅ '+group.name+' 正确', ok:true, pts:group.score }); score += group.score; }
        else { details[1].items.push({ text:'❌ '+group.name+' 未连接', ok:false, pts:0 }); }
    });
    return { score: Math.min(score, maxScore), maxScore, details: details };
}
function gradeBlocklyFromState(state, blockTypes, maxScore) {
    var details = []; var score = 0;
    details.push({ group:'🧩 积木编程 ('+maxScore+'分)', items:[] });
    if (!state) { details[0].items.push({ text:'❌ 工作区未加载', ok:false, pts:0 }); return { score:0, maxScore, details:details }; }
    var blks = (state.blocks&&state.blocks.blocks)||[]; var all = [];
    (function w(l){ for(var i=0;i<l.length;i++){ all.push(l[i]); if(l[i].blocks) w(l[i].blocks); } })(blks);
    blockTypes.forEach(function(bt){
        if (all.some(function(b){return b.type===bt.type;})) { details[0].items.push({ text:'✅ '+bt.label, ok:true, pts:bt.pts }); score += bt.pts; }
        else { details[0].items.push({ text:'❌ '+bt.label, ok:false, pts:0 }); }
    });
    return { score: Math.min(score, maxScore), maxScore, details:details };
}
function submitForGrading() {
    if (blocklyWorkspace) saveWorkspaceState();
    var cA = gradeCircuitV7('A', EXPECTED_COMPONENTS_A7, WIRE_GROUPS_A7, 24);
    var cB = gradeCircuitV7('B', EXPECTED_COMPONENTS_B7, WIRE_GROUPS_B7, 16);
    var bA = gradeBlocklyFromState(wsStateA, [{type:'on_temp_update',label:'温度更新事件',pts:8},{type:'mqtt_publish_a',label:'MQTT发布积木',pts:8},{type:'servo_set',label:'舵机控制积木',pts:10},{type:'controls_if',label:'条件判断',pts:5},{type:'lcd_print_a',label:'LCD显示',pts:4}], 35);
    var bB = gradeBlocklyFromState(wsStateB, [{type:'on_button_press',label:'按钮事件',pts:8},{type:'get_button',label:'按钮数据',pts:7},{type:'mqtt_publish_b',label:'MQTT发布',pts:8},{type:'controls_if',label:'条件判断',pts:6},{type:'lcd_print_b',label:'LCD显示',pts:6}], 35);
    var total = cA.score + cB.score + bA.score + bB.score; var maxT = 110;
    var cls = total >= 90 ? 'great' : total >= 70 ? 'good' : 'fail';
    var html = '<h3>📋 实验七批改报告</h3><div class=\"grade-total '+cls+'\">'+total+'/'+maxT+'</div>';
    html += '<div style=\"text-align:center;font-size:0.8rem;\">电路'+cA.score+'/'+cA.maxScore+' + 板A'+bA.score+'/'+bA.maxScore+' + 板B'+bB.score+'/'+bB.maxScore+'</div>';
    [{ title:'🔵 板A电路', res:cA },{ title:'🟢 板B电路', res:cB },{ title:'🔵 板A积木', res:bA },{ title:'🟢 板B积木', res:bB }].forEach(function(sec){
        html += '<div class=\"grade-section\"><h4>'+sec.title+'</h4>';
        sec.res.details.forEach(function(g){ g.items.forEach(function(it){ html += '<div class=\"detail-item '+(it.ok?'pass':'fail')+'\">'+it.text+'</div>'; }); });
        html += '</div>';
    });
    html += '<button class=\"btn-close-grade\" onclick=\"hideGradingResult()\">关闭</button>';
    document.getElementById('gradeDialog').innerHTML = html;
    document.getElementById('gradeOverlay').classList.add('show');
}
"""

c = c[:old_grading] + new_grading + c[old_grading_end:]

# ============ TOOLBOX XML ============
old_tb_a = c.find("const toolboxA = `")
old_tb_end = c.find("const toolboxB = `", old_tb_a)
# Replace toolboxA
tb_a_start = c.find('<xml', old_tb_a)
tb_a_end = c.find('</xml>`;', tb_a_start) + len('</xml>`;')
new_tb_a = '''<xml xmlns="https://developers.google.com/blockly/xml">
  <category name="📡 事件" colour="230"><block type="on_temp_update"></block></category>
  <category name="🌡 传感器" colour="160"><block type="get_temperature"></block><block type="get_humidity"></block></category>
  <category name="📨 MQTT通信" colour="60"><block type="mqtt_publish_a"><value name="PAYLOAD"><shadow type="text"><field name="TEXT">消息</field></shadow></value></block><block type="mqtt_subscribe_a"></block></category>
  <category name="🪟 舵机" colour="290"><block type="servo_set"></block></category>
  <category name="🖥️ LCD" colour="200"><block type="lcd_print_a"><value name="TEXT"><shadow type="text"><field name="TEXT"></field></shadow></value></block><block type="lcd_clear_a"></block></category>
  <category name="⏱ 控制" colour="330"><block type="wait_sec_a"></block></category>
  <category name="📐 逻辑" colour="210"><block type="controls_if"></block><block type="logic_compare"></block><block type="logic_operation"></block><block type="logic_boolean"></block></category>
  <category name="📝 文本" colour="160"><block type="text"></block><block type="text_equals"></block><block type="text_join"></block></category>
  <category name="🔢 数学" colour="230"><block type="math_number"></block><block type="math_arithmetic"></block></category>
</xml>`;'''
c = c[:tb_a_start] + new_tb_a + c[tb_a_end:]

# Replace toolboxB
tb_b_start = c.find('<xml', c.find("const toolboxB = `"))
tb_b_end = c.find('</xml>`;', tb_b_start) + len('</xml>`;')
new_tb_b = '''<xml xmlns="https://developers.google.com/blockly/xml">
  <category name="📡 事件" colour="230"><block type="on_button_press"></block></category>
  <category name="🔘 按钮" colour="160"><block type="get_button"></block></category>
  <category name="📨 MQTT通信" colour="60"><block type="mqtt_publish_b"><value name="PAYLOAD"><shadow type="text"><field name="TEXT">消息</field></shadow></value></block><block type="mqtt_subscribe_b"></block></category>
  <category name="🖥️ LCD" colour="200"><block type="lcd_print_b"><value name="TEXT"><shadow type="text"><field name="TEXT"></field></shadow></value></block><block type="lcd_clear_b"></block></category>
  <category name="⏱ 控制" colour="330"><block type="wait_sec_b"></block></category>
  <category name="📐 逻辑" colour="210"><block type="controls_if"></block><block type="logic_compare"></block><block type="logic_operation"></block><block type="logic_boolean"></block></category>
  <category name="📝 文本" colour="160"><block type="text"></block><block type="text_equals"></block><block type="text_join"></block></category>
  <category name="🔢 数学" colour="230"><block type="math_number"></block><block type="math_arithmetic"></block></category>
</xml>`;'''
c = c[:tb_b_start] + new_tb_b + c[tb_b_end:]

# ============ WRITE ============
with open('D:/myproject/仿真实验七 智能窗.html', 'w', encoding='utf-8-sig') as f:
    f.write(c)
print('All Experiment 7 adaptations applied successfully!')
