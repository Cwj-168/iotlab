// ==================== IoT 智能体 聊天机器人 ====================
// 使用方法：在HTML页面</body>前加入：
// <script src="iot-chatbot.js"></script>

(function() {
// IoT 关键词库
const IOT_KEYWORDS = [
    '物联网','iot','传感器','esp32','esp8266','arduino','单片机','嵌入式',
    'rfid','射频','读卡器','标签','门禁','刷卡',
    'mqtt','通信','协议','发布','订阅','主题','broker',
    '温湿度','温度','湿度','dht22','dht11','光照','声音','雨滴','红外','人体感应',
    'lcd','显示屏','oled','数码管','液晶',
    'led','灯','发光','指示','控制',
    '蜂鸣器','报警','警报','声音','鸣叫',
    '继电器','开关','控制','电路',
    '舵机','电机','角度','转动','伺服',
    '闸机','通道','门禁','开门','关门',
    'wifi','蓝牙','zigbee','lora','无线','通信',
    'gpio','引脚','接线','连线','电路','连接',
    '编程','代码','blockly','积木','程序','逻辑',
    '数据','采集','监测','监控','上传','远程',
    '智能家居','智慧校园','智慧图书馆','智慧教室',
    '电源','电压','电流','电阻','3.3v','5v','gnd','vcc',
    '串口','i2c','spi','总线','接口',
    '云平台','服务器','onenet','阿里云','百度云',
];

// IoT 知识库
const IOT_KNOWLEDGE = {
    '传感器': '传感器是物联网的基础设备，用于采集环境数据。常见类型包括：\n• 温湿度传感器(DHT22/DHT11) — 测量温度(-40~80°C)和湿度(0~100%)\n• 光照传感器(BH1750) — 测量光照强度(lx)\n• 声音传感器 — 检测环境声音强弱\n• 红外传感器(PIR) — 检测人体移动\n• 雨滴传感器 — 检测是否下雨\n• RFID读卡器(RC522) — 读取13.56MHz射频标签',
    'esp32': 'ESP32是乐鑫科技推出的物联网开发板，特点：\n• 双核处理器，主频240MHz\n• 内置WiFi和蓝牙4.2\n• 多达34个GPIO引脚\n• 支持ADC/DAC/I2C/SPI/UART等接口\n• 适合物联网原型开发和学习',
    'rfid': 'RFID(射频识别)是一种非接触式自动识别技术：\n• 频率：125kHz(低频), 13.56MHz(高频，如RC522), 900MHz(超高频)\n• 每个标签有唯一UID(如E4 5A 3B 81)\n• 应用：图书馆借阅、门禁考勤、物流追踪、动物识别\n• 实验中使用SPI接口连接ESP32',
    'mqtt': 'MQTT是一种轻量级物联网通信协议：\n• 基于发布/订阅模式，适合低带宽网络\n• 核心概念：Broker(服务器)、Topic(主题)、Publisher(发布者)、Subscriber(订阅者)\n• 常见Topic格式：sensor/temperature、device/status\n• QoS等级：0(最多一次)、1(至少一次)、2(恰好一次)',
    '默认': '物联网(Internet of Things, IoT)是将物理设备连接到互联网的网络系统，使设备能够收集和交换数据。在本仿真平台中，你可以通过拖拽元器件、连接引脚、编写Blockly积木程序来学习物联网的工作原理。\n\n常见的物联网架构分为三层：\n• 感知层 — 传感器采集数据\n• 网络层 — WiFi/MQTT传输数据\n• 应用层 — 数据分析与展示',
};

function isIotQuestion(text) {
    const lower = text.toLowerCase();
    return IOT_KEYWORDS.some(kw => lower.includes(kw.toLowerCase()));
}

function getIotResponse(text) {
    const lower = text.toLowerCase();
    // 匹配知识库
    for (const [key, answer] of Object.entries(IOT_KNOWLEDGE)) {
        if (key === '默认') continue;
        if (lower.includes(key.toLowerCase())) {
            return answer;
        }
    }
    // 问候
    if (/你好|hello|hi|嗨/.test(lower)) {
        return '你好！我是物联网教学助手🤖 你可以向我提问任何物联网相关的问题，比如：\n• "ESP32有哪些引脚功能？"\n• "MQTT协议如何工作？"\n• "RFID是什么？"\n• "传感器怎么接线？"';
    }
    // 感谢
    if (/谢谢|感谢|thanks/.test(lower)) {
        return '不客气！有问题随时问我，祝你学习愉快 🎓';
    }
    // 通用回答
    return IOT_KNOWLEDGE['默认'];
}

// ===== 构建UI =====
const chatCSS = `
.iot-chat-btn {
    position:fixed; bottom:24px; right:24px; width:56px; height:56px;
    border-radius:50%; background:linear-gradient(135deg,#3498db,#2ecc71);
    color:#fff; border:none; cursor:pointer; z-index:9999;
    font-size:1.6rem; box-shadow:0 4px 20px rgba(52,152,219,0.5);
    transition:0.3s; display:flex; align-items:center; justify-content:center;
}
.iot-chat-btn:hover { transform:scale(1.1); }
.iot-chat-dialog {
    position:fixed; bottom:90px; right:24px; width:380px; height:500px;
    background:#fff; border-radius:16px; box-shadow:0 10px 40px rgba(0,0,0,0.25);
    z-index:9998; display:none; flex-direction:column; overflow:hidden;
}
.iot-chat-dialog.show { display:flex; }
.iot-chat-header {
    background:linear-gradient(135deg,#2c3e50,#3498db); color:#fff;
    padding:14px 18px; display:flex; align-items:center; gap:10px;
}
.iot-chat-header .bot-icon { font-size:1.5rem; }
.iot-chat-header .bot-title { font-weight:700; font-size:0.9rem; }
.iot-chat-header .bot-sub { font-size:0.7rem; opacity:0.8; }
.iot-chat-header .btn-close { margin-left:auto; background:none; border:none; color:#fff; font-size:1.3rem; cursor:pointer; }
.iot-chat-body {
    flex:1; overflow-y:auto; padding:14px; background:#f5f7fa;
    display:flex; flex-direction:column; gap:10px;
}
.iot-chat-body .msg {
    max-width:80%; padding:10px 14px; border-radius:14px; font-size:0.78rem;
    line-height:1.5; white-space:pre-wrap; word-break:break-word;
}
.iot-chat-body .msg.bot { align-self:flex-start; background:#fff; color:#333; border-bottom-left-radius:4px; }
.iot-chat-body .msg.user { align-self:flex-end; background:#3498db; color:#fff; border-bottom-right-radius:4px; }
.iot-chat-input-area {
    display:flex; padding:10px; border-top:1px solid #eee; gap:8px; background:#fff;
}
.iot-chat-input-area input {
    flex:1; padding:10px 14px; border-radius:20px; border:1.5px solid #ddd;
    font-size:0.82rem; outline:none;
}
.iot-chat-input-area input:focus { border-color:#3498db; }
.iot-chat-input-area button {
    padding:10px 18px; border-radius:20px; border:none;
    background:#3498db; color:#fff; font-weight:700; cursor:pointer; font-size:0.82rem;
}
.iot-chat-input-area button:hover { background:#2980b9; }
.preset-chips { display:flex; flex-wrap:wrap; gap:6px; padding:4px 0; }
.preset-chip { padding:6px 12px; border-radius:16px; border:1px solid #3498db; background:#fff; color:#3498db; cursor:pointer; font-size:0.7rem; transition:0.15s; white-space:nowrap; }
.preset-chip:hover { background:#3498db; color:#fff; }
@media(max-width:500px){ .iot-chat-dialog{width:90vw;right:5vw;height:60vh;} }
`;

const style = document.createElement('style');
style.textContent = chatCSS;
document.head.appendChild(style);

// HTML
const chatHTML = `
<div class="iot-chat-btn" id="iotChatBtn" title="IoT智能助手">🤖</div>
<div class="iot-chat-dialog" id="iotChatDialog">
    <div class="iot-chat-header">
        <span class="bot-icon">🤖</span>
        <div><div class="bot-title">IoT 智能助手</div><div class="bot-sub">物联网知识问答</div></div>
        <button class="btn-close" onclick="document.getElementById('iotChatDialog').classList.remove('show')">✕</button>
    </div>
    <div class="iot-chat-body" id="iotChatBody">
        <div class="msg bot">你好！我是物联网教学助手🤖
你可以向我提问任何物联网相关的问题。

例如：
• ESP32有哪些引脚？
• MQTT是如何工作的？
• RFID是什么原理？
• 传感器怎么接线？</div>
	        <div class="preset-chips">
	            <span class="preset-chip" onclick="askPreset('ESP32有哪些引脚功能？')">ESP32引脚</span>
	            <span class="preset-chip" onclick="askPreset('MQTT协议是如何工作的？')">MQTT原理</span>
	            <span class="preset-chip" onclick="askPreset('RFID是什么原理？')">RFID原理</span>
	            <span class="preset-chip" onclick="askPreset('传感器有哪些类型？')">传感器类型</span>
	            <span class="preset-chip" onclick="askPreset('DHT22温湿度传感器怎么接线？')">DHT22接线</span>
	            <span class="preset-chip" onclick="askPreset('物联网的三层架构是什么？')">物联网架构</span>
	        </div>
    </div>
    <div class="iot-chat-input-area">
        <input type="text" id="iotChatInput" placeholder="输入物联网相关问题..." onkeydown="if(event.key==='Enter')sendIotMessage()">
        <button onclick="sendIotMessage()">发送</button>
    </div>
</div>
`;

const container = document.createElement('div');
container.innerHTML = chatHTML;
document.body.appendChild(container);

// 交互逻辑
document.getElementById('iotChatBtn').addEventListener('click', function() {
    const dlg = document.getElementById('iotChatDialog');
    dlg.classList.toggle('show');
    if (dlg.classList.contains('show')) {
        document.getElementById('iotChatInput').focus();
    }
});

window.askPreset = function(question) {
    document.getElementById('iotChatInput').value = question;
    sendIotMessage();
};

window.sendIotMessage = function() {
    const input = document.getElementById('iotChatInput');
    const text = input.value.trim();
    if (!text) return;

    const body = document.getElementById('iotChatBody');
    // 用户消息
    body.innerHTML += `<div class="msg user">${escapeHtml(text)}</div>`;

    // 判断是否IoT相关
    let reply;
    if (isIotQuestion(text)) {
        reply = getIotResponse(text);
    } else {
        reply = '抱歉，我只能回答物联网(IoT)相关的问题。你可以尝试问我：\n• 什么是ESP32？\n• MQTT协议如何工作？\n• 传感器有哪些类型？\n• RFID是什么原理？';
    }

    // 模拟延迟
    setTimeout(() => {
        body.innerHTML += `<div class="msg bot">${escapeHtml(reply)}</div>`;
        body.scrollTop = body.scrollHeight;
    }, 500);

    input.value = '';
    body.scrollTop = body.scrollHeight;
};

function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}
})();
