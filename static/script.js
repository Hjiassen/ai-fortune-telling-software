// 全局变量
let currentUser = null;
let authToken = null;

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    // 初始化选择器
    initializeSelectors();
    
    // 检查是否有保存的登录状态
    const savedToken = localStorage.getItem('authToken');
    if (savedToken) {
        authToken = savedToken;
        // 验证 token 是否有效
        validateToken();
    }
});

// 初始化选择器
function initializeSelectors() {
    // 初始化年份选择器
    initializeYearSelector();
    
    // 初始化日期选择器
    initializeDaySelector();
    
    // 初始化分钟选择器
    initializeMinuteSelector();
    
    // 添加月份和年份变化监听器
    document.getElementById('birth-month').addEventListener('change', updateDaySelector);
    document.getElementById('birth-year').addEventListener('change', updateDaySelector);
}

// 初始化年份选择器
function initializeYearSelector() {
    const yearSelect = document.getElementById('birth-year');
    const currentYear = new Date().getFullYear();
    
    // 生成1900年到当前年份的选项
    for (let year = currentYear; year >= 1900; year--) {
        const option = document.createElement('option');
        option.value = year;
        option.textContent = year + '年';
        yearSelect.appendChild(option);
    }
}

// 初始化日期选择器
function initializeDaySelector() {
    updateDaySelector();
}

// 更新日期选择器
function updateDaySelector() {
    const yearSelect = document.getElementById('birth-year');
    const monthSelect = document.getElementById('birth-month');
    const daySelect = document.getElementById('birth-day');
    
    // 清空现有选项
    daySelect.innerHTML = '<option value="">请选择日期</option>';
    
    const year = parseInt(yearSelect.value);
    const month = parseInt(monthSelect.value);
    
    if (year && month) {
        // 获取该月的天数
        const daysInMonth = new Date(year, month, 0).getDate();
        
        // 生成日期选项
        for (let day = 1; day <= daysInMonth; day++) {
            const option = document.createElement('option');
            option.value = day;
            option.textContent = day + '日';
            daySelect.appendChild(option);
        }
    }
}

// 初始化分钟选择器
function initializeMinuteSelector() {
    const minuteSelect = document.getElementById('birth-minute');
    
    // 生成0-59分钟的选项
    for (let minute = 0; minute < 60; minute += 5) {
        const option = document.createElement('option');
        option.value = minute;
        option.textContent = minute.toString().padStart(2, '0') + '分';
        minuteSelect.appendChild(option);
    }
}

// 显示/隐藏标签页
function showTab(tabName) {
    // 隐藏所有表单
    document.querySelectorAll('.auth-form').forEach(form => {
        form.classList.remove('active');
    });
    
    // 移除所有按钮的 active 类
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // 显示选中的表单
    document.getElementById(tabName + '-form').classList.add('active');
    
    // 激活对应的按钮
    event.target.classList.add('active');
}

// 用户注册
async function register(event) {
    event.preventDefault();
    
    const username = document.getElementById('reg-username').value;
    const email = document.getElementById('reg-email').value;
    const password = document.getElementById('reg-password').value;
    
    try {
        const response = await fetch('/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                username: username,
                email: email,
                password: password
            })
        });
        
        if (response.ok) {
            showMessage('注册成功！请登录。', 'success');
            showTab('login');
        } else {
            const error = await response.json();
            showMessage('注册失败：' + error.detail, 'error');
        }
    } catch (error) {
        showMessage('网络错误，请稍后重试。', 'error');
    }
}

// 用户登录
async function login(event) {
    event.preventDefault();
    
    const username = document.getElementById('login-username').value;
    const password = document.getElementById('login-password').value;
    
    try {
        const formData = new FormData();
        formData.append('username', username);
        formData.append('password', password);
        
        const response = await fetch('/login', {
            method: 'POST',
            body: formData
        });
        
        if (response.ok) {
            const data = await response.json();
            authToken = data.access_token;
            localStorage.setItem('authToken', authToken);
            
            // 获取用户信息
            await getUserInfo();
            showMainApp();
            showMessage('登录成功！', 'success');
        } else {
            const error = await response.json();
            showMessage('登录失败：' + error.detail, 'error');
        }
    } catch (error) {
        showMessage('网络错误，请稍后重试。', 'error');
    }
}

// 获取用户信息
async function getUserInfo() {
    try {
        const response = await fetch('/me', {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (response.ok) {
            currentUser = await response.json();
            document.getElementById('welcome-msg').textContent = `欢迎，${currentUser.username}！`;
        }
    } catch (error) {
        console.error('获取用户信息失败：', error);
    }
}

// 验证 token
async function validateToken() {
    try {
        const response = await fetch('/me', {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (response.ok) {
            currentUser = await response.json();
            document.getElementById('welcome-msg').textContent = `欢迎，${currentUser.username}！`;
            showMainApp();
        } else {
            // Token 无效，清除本地存储
            localStorage.removeItem('authToken');
            authToken = null;
        }
    } catch (error) {
        localStorage.removeItem('authToken');
        authToken = null;
    }
}

// 显示主应用
function showMainApp() {
    document.querySelector('.auth-section').style.display = 'none';
    document.getElementById('main-app').style.display = 'block';
    loadHistory();
}

// 退出登录
function logout() {
    authToken = null;
    currentUser = null;
    localStorage.removeItem('authToken');
    
    document.querySelector('.auth-section').style.display = 'block';
    document.getElementById('main-app').style.display = 'none';
    document.getElementById('result-section').style.display = 'none';
    
    // 重置表单
    document.querySelectorAll('form').forEach(form => form.reset());
}

// 计算生辰八字
async function calculateFortune(event) {
    event.preventDefault();
    
    if (!authToken) {
        showMessage('请先登录！', 'error');
        return;
    }
    
    const birthYear = parseInt(document.getElementById('birth-year').value);
    const birthMonth = parseInt(document.getElementById('birth-month').value);
    const birthDay = parseInt(document.getElementById('birth-day').value);
    const birthHour = parseInt(document.getElementById('birth-hour').value);
    const birthMinute = parseInt(document.getElementById('birth-minute').value);
    
    // 显示加载状态
    showLoading();
    
    try {
        // 计算八字
        const baziResponse = await fetch('/calculate-bazi', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({
                birth_year: birthYear,
                birth_month: birthMonth,
                birth_day: birthDay,
                birth_hour: birthHour,
                birth_minute: birthMinute
            })
        });
        
        if (baziResponse.ok) {
            const baziData = await baziResponse.json();
            displayBaziResult(baziData);
            
            // 保存记录并获取 AI 分析
            const saveResponse = await fetch('/save-fortune-record', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${authToken}`
                },
                body: JSON.stringify({
                    birth_year: birthYear,
                    birth_month: birthMonth,
                    birth_day: birthDay,
                    birth_hour: birthHour,
                    birth_minute: birthMinute
                })
            });
            
            if (saveResponse.ok) {
                const record = await saveResponse.json();
                displayAIAnalysis(record.ai_analysis);
                loadHistory(); // 刷新历史记录
            }
        } else {
            const error = await baziResponse.json();
            showMessage('计算失败：' + error.detail, 'error');
        }
    } catch (error) {
        showMessage('网络错误，请稍后重试。', 'error');
    }
}

// 显示八字结果
function displayBaziResult(data) {
    const resultDiv = document.getElementById('bazi-result');
    resultDiv.innerHTML = `
        <h4>您的生辰八字</h4>
        <div class="bazi-display">
            <div class="pillar">
                <span class="pillar-label">年柱：</span>
                <span class="pillar-value">${data.year_pillar}</span>
            </div>
            <div class="pillar">
                <span class="pillar-label">月柱：</span>
                <span class="pillar-value">${data.month_pillar}</span>
            </div>
            <div class="pillar">
                <span class="pillar-label">日柱：</span>
                <span class="pillar-value">${data.day_pillar}</span>
            </div>
            <div class="pillar">
                <span class="pillar-label">时柱：</span>
                <span class="pillar-value">${data.hour_pillar}</span>
            </div>
        </div>
        <div class="five-elements">
            <h5>五行分布</h5>
            <div class="elements-grid">
                <span class="element">木：${data.five_elements.木}个</span>
                <span class="element">火：${data.five_elements.火}个</span>
                <span class="element">土：${data.five_elements.土}个</span>
                <span class="element">金：${data.five_elements.金}个</span>
                <span class="element">水：${data.five_elements.水}个</span>
            </div>
        </div>
    `;
    
    document.getElementById('result-section').style.display = 'block';
}

// 显示 AI 分析
function displayAIAnalysis(analysis) {
    const analysisDiv = document.getElementById('ai-analysis');
    
    // 将 Markdown 转换为 HTML
    const htmlContent = markdownToHtml(analysis);
    
    analysisDiv.innerHTML = `
        <h4>AI 智能分析</h4>
        <div class="analysis-content">${htmlContent}</div>
    `;
}

// Markdown 转 HTML 函数
function markdownToHtml(markdown) {
    if (!markdown) return '';
    
    return markdown
        // 标题
        .replace(/^### (.*$)/gim, '<h3>$1</h3>')
        .replace(/^## (.*$)/gim, '<h2>$1</h2>')
        .replace(/^# (.*$)/gim, '<h1>$1</h1>')
        
        // 粗体和斜体
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        
        // 列表
        .replace(/^\* (.*$)/gim, '<li>$1</li>')
        .replace(/^\d+\. (.*$)/gim, '<li>$1</li>')
        
        // 段落
        .replace(/\n\n/g, '</p><p>')
        .replace(/^(?!<[h|l])/gm, '<p>')
        .replace(/(?<!>)$/gm, '</p>')
        
        // 换行
        .replace(/\n/g, '<br>')
        
        // 清理多余的标签
        .replace(/<p><\/p>/g, '')
        .replace(/<p>(<h[1-6]>)/g, '$1')
        .replace(/(<\/h[1-6]>)<\/p>/g, '$1')
        .replace(/<p>(<li>)/g, '<ul>$1')
        .replace(/(<\/li>)<\/p>/g, '$1</ul>')
        
        // 清理空段落
        .replace(/<p>\s*<\/p>/g, '');
}

// 显示加载状态
function showLoading() {
    const resultDiv = document.getElementById('bazi-result');
    const analysisDiv = document.getElementById('ai-analysis');
    
    resultDiv.innerHTML = `
        <div class="loading">
            <div class="spinner"></div>
            <p>正在计算生辰八字...</p>
        </div>
    `;
    
    analysisDiv.innerHTML = `
        <div class="loading">
            <div class="spinner"></div>
            <p>AI 正在分析您的命理...</p>
        </div>
    `;
    
    document.getElementById('result-section').style.display = 'block';
}

// 加载历史记录
async function loadHistory() {
    if (!authToken) return;
    
    try {
        const response = await fetch('/fortune-records', {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (response.ok) {
            const records = await response.json();
            displayHistory(records);
        }
    } catch (error) {
        console.error('加载历史记录失败：', error);
    }
}

// 显示历史记录
function displayHistory(records) {
    const historyList = document.getElementById('history-list');
    
    if (records.length === 0) {
        historyList.innerHTML = '<p class="no-records">暂无历史记录</p>';
        return;
    }
    
    historyList.innerHTML = records.map(record => `
        <div class="history-item" onclick="viewRecord(${record.id})">
            <h4>${record.birth_year}年${record.birth_month}月${record.birth_day}日 ${record.birth_hour}时${record.birth_minute}分</h4>
            <div class="date">${new Date(record.created_at).toLocaleString('zh-CN')}</div>
            <div class="bazi-info">
                ${record.year_pillar} ${record.month_pillar} ${record.day_pillar} ${record.hour_pillar}
            </div>
        </div>
    `).join('');
}

// 查看记录详情
async function viewRecord(recordId) {
    try {
        const response = await fetch(`/fortune-records/${recordId}`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (response.ok) {
            const record = await response.json();
            
            // 显示八字结果
            const baziData = {
                year_pillar: record.year_pillar,
                month_pillar: record.month_pillar,
                day_pillar: record.day_pillar,
                hour_pillar: record.hour_pillar,
                five_elements: {
                    木: 0, 火: 0, 土: 0, 金: 0, 水: 0
                }
            };
            
            displayBaziResult(baziData);
            displayAIAnalysis(record.ai_analysis);
            
            // 滚动到结果区域
            document.getElementById('result-section').scrollIntoView({ behavior: 'smooth' });
        }
    } catch (error) {
        showMessage('加载记录失败', 'error');
    }
}

// 显示消息
function showMessage(message, type = 'info') {
    // 移除现有消息
    const existingMessage = document.querySelector('.message');
    if (existingMessage) {
        existingMessage.remove();
    }
    
    // 创建新消息
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}`;
    messageDiv.textContent = message;
    
    // 插入到页面顶部
    const container = document.querySelector('.container');
    container.insertBefore(messageDiv, container.firstChild);
    
    // 3秒后自动移除
    setTimeout(() => {
        if (messageDiv.parentNode) {
            messageDiv.remove();
        }
    }, 3000);
}
