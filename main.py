from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import List
import os

from config import settings
from database import get_db, engine
from models import Base, User, FortuneRecord
from schemas import (
    UserCreate, User as UserSchema, UserLogin, Token,
    FortuneRecordCreate, FortuneRecord as FortuneRecordSchema,
    BaziCalculationRequest, BaziResult
)
from auth import (
    authenticate_user, create_access_token, get_current_active_user,
    get_password_hash, get_user
)
from bazi_calculator import BaziCalculator
from openai_service import OpenAIService

# 创建数据库表
Base.metadata.create_all(bind=engine)

# 创建 FastAPI 应用
app = FastAPI(
    title=settings.APP_NAME,
    description="基于 OpenAI 和 FastAPI 的生辰八字算命应用系统",
    version="1.0.0"
)

# 挂载静态文件
if not os.path.exists("static"):
    os.makedirs("static")
app.mount("/static", StaticFiles(directory="static"), name="static")

# 初始化服务
bazi_calculator = BaziCalculator()
openai_service = OpenAIService()

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """返回主页"""
    return """
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>AI 生辰八字算命系统</title>
        <link rel="stylesheet" href="/static/style.css">
    </head>
    <body>
        <div class="container">
            <header>
                <h1>AI 生辰八字算命系统</h1>
                <p>基于传统命理学与现代 AI 技术的智能算命平台</p>
            </header>
            
            <main>
                <div class="auth-section">
                    <div class="auth-tabs">
                        <button class="tab-btn active" onclick="showTab('login')">登录</button>
                        <button class="tab-btn" onclick="showTab('register')">注册</button>
                    </div>
                    
                    <div id="login-form" class="auth-form active">
                        <h2>用户登录</h2>
                        <form onsubmit="login(event)">
                            <div class="form-group">
                                <label for="login-username">用户名</label>
                                <input type="text" id="login-username" required>
                            </div>
                            <div class="form-group">
                                <label for="login-password">密码</label>
                                <input type="password" id="login-password" required>
                            </div>
                            <button type="submit" class="btn-primary">登录</button>
                        </form>
                    </div>
                    
                    <div id="register-form" class="auth-form">
                        <h2>用户注册</h2>
                        <form onsubmit="register(event)">
                            <div class="form-group">
                                <label for="reg-username">用户名</label>
                                <input type="text" id="reg-username" required>
                            </div>
                            <div class="form-group">
                                <label for="reg-email">邮箱</label>
                                <input type="email" id="reg-email" required>
                            </div>
                            <div class="form-group">
                                <label for="reg-password">密码</label>
                                <input type="password" id="reg-password" required>
                            </div>
                            <button type="submit" class="btn-primary">注册</button>
                        </form>
                    </div>
                </div>
                
                <div id="main-app" class="main-app" style="display: none;">
                    <div class="user-info">
                        <span id="welcome-msg"></span>
                        <button onclick="logout()" class="btn-secondary">退出登录</button>
                    </div>
                    
                    <div class="fortune-section">
                        <h2>生辰八字算命</h2>
                        <form onsubmit="calculateFortune(event)">
                            <div class="form-row">
                                <div class="form-group">
                                    <label for="birth-year">出生年份</label>
                                    <select id="birth-year" required>
                                        <option value="">请选择年份</option>
                                    </select>
                                </div>
                                <div class="form-group">
                                    <label for="birth-month">出生月份</label>
                                    <select id="birth-month" required>
                                        <option value="">请选择月份</option>
                                        <option value="1">1月</option>
                                        <option value="2">2月</option>
                                        <option value="3">3月</option>
                                        <option value="4">4月</option>
                                        <option value="5">5月</option>
                                        <option value="6">6月</option>
                                        <option value="7">7月</option>
                                        <option value="8">8月</option>
                                        <option value="9">9月</option>
                                        <option value="10">10月</option>
                                        <option value="11">11月</option>
                                        <option value="12">12月</option>
                                    </select>
                                </div>
                                <div class="form-group">
                                    <label for="birth-day">出生日期</label>
                                    <select id="birth-day" required>
                                        <option value="">请选择日期</option>
                                    </select>
                                </div>
                            </div>
                            <div class="form-row">
                                <div class="form-group">
                                    <label for="birth-hour">出生时辰</label>
                                    <select id="birth-hour" required>
                                        <option value="">请选择时辰</option>
                                        <option value="23">子时 (23:00-01:00)</option>
                                        <option value="1">丑时 (01:00-03:00)</option>
                                        <option value="3">寅时 (03:00-05:00)</option>
                                        <option value="5">卯时 (05:00-07:00)</option>
                                        <option value="7">辰时 (07:00-09:00)</option>
                                        <option value="9">巳时 (09:00-11:00)</option>
                                        <option value="11">午时 (11:00-13:00)</option>
                                        <option value="13">未时 (13:00-15:00)</option>
                                        <option value="15">申时 (15:00-17:00)</option>
                                        <option value="17">酉时 (17:00-19:00)</option>
                                        <option value="19">戌时 (19:00-21:00)</option>
                                        <option value="21">亥时 (21:00-23:00)</option>
                                    </select>
                                </div>
                                <div class="form-group">
                                    <label for="birth-minute">出生分钟</label>
                                    <select id="birth-minute" required>
                                        <option value="">请选择分钟</option>
                                    </select>
                                </div>
                            </div>
                            <button type="submit" class="btn-primary">开始算命</button>
                        </form>
                    </div>
                    
                    <div id="result-section" class="result-section" style="display: none;">
                        <h3>八字分析结果</h3>
                        <div id="bazi-result"></div>
                        <div id="ai-analysis"></div>
                    </div>
                    
                    <div class="history-section">
                        <h3>历史记录</h3>
                        <div id="history-list"></div>
                    </div>
                </div>
            </main>
        </div>
        
        <script src="/static/script.js"></script>
    </body>
    </html>
    """

# 用户注册
@app.post("/register", response_model=UserSchema)
async def register(user: UserCreate, db: Session = Depends(get_db)):
    """用户注册"""
    # 检查用户名是否已存在
    if get_user(db, user.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )
    
    # 检查邮箱是否已存在
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱已被注册"
        )
    
    # 创建新用户
    hashed_password = get_password_hash(user.password)
    db_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user

# 用户登录
@app.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """用户登录"""
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

# 获取当前用户信息
@app.get("/me", response_model=UserSchema)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    """获取当前用户信息"""
    return current_user

# 计算生辰八字
@app.post("/calculate-bazi", response_model=BaziResult)
async def calculate_bazi(
    request: BaziCalculationRequest,
    current_user: User = Depends(get_current_active_user)
):
    """计算生辰八字"""
    # 计算八字
    bazi_data = bazi_calculator.calculate_bazi(
        request.birth_year, request.birth_month, 
        request.birth_day, request.birth_hour
    )
    
    # 分析五行
    five_elements = bazi_calculator.get_five_elements_analysis(bazi_data)
    
    # 生成分析文本
    analysis = f"""
    您的生辰八字为：
    年柱：{bazi_data['year_pillar']}
    月柱：{bazi_data['month_pillar']}
    日柱：{bazi_data['day_pillar']}
    时柱：{bazi_data['hour_pillar']}
    
    五行分布：木{five_elements['木']}个，火{five_elements['火']}个，土{five_elements['土']}个，金{five_elements['金']}个，水{five_elements['水']}个
    """
    
    return BaziResult(
        year_pillar=bazi_data['year_pillar'],
        month_pillar=bazi_data['month_pillar'],
        day_pillar=bazi_data['day_pillar'],
        hour_pillar=bazi_data['hour_pillar'],
        five_elements=five_elements,
        analysis=analysis
    )

# 保存算命记录
@app.post("/save-fortune-record", response_model=FortuneRecordSchema)
async def save_fortune_record(
    record: FortuneRecordCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """保存算命记录"""
    # 计算八字
    bazi_data = bazi_calculator.calculate_bazi(
        record.birth_year, record.birth_month,
        record.birth_day, record.birth_hour
    )
    
    # 使用 AI 分析
    five_elements = bazi_calculator.get_five_elements_analysis(bazi_data)
    birth_info = {
        'year': record.birth_year,
        'month': record.birth_month,
        'day': record.birth_day,
        'hour': record.birth_hour,
        'minute': record.birth_minute
    }
    ai_analysis = await openai_service.analyze_bazi(bazi_data, five_elements, birth_info)
    
    # 创建记录
    db_record = FortuneRecord(
        user_id=current_user.id,
        birth_year=record.birth_year,
        birth_month=record.birth_month,
        birth_day=record.birth_day,
        birth_hour=record.birth_hour,
        birth_minute=record.birth_minute,
        year_pillar=bazi_data['year_pillar'],
        month_pillar=bazi_data['month_pillar'],
        day_pillar=bazi_data['day_pillar'],
        hour_pillar=bazi_data['hour_pillar'],
        ai_analysis=ai_analysis
    )
    
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    
    return db_record

# 获取用户历史记录
@app.get("/fortune-records", response_model=List[FortuneRecordSchema])
async def get_fortune_records(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """获取用户历史记录"""
    records = db.query(FortuneRecord).filter(
        FortuneRecord.user_id == current_user.id
    ).order_by(FortuneRecord.created_at.desc()).all()
    
    return records

# 获取特定记录详情
@app.get("/fortune-records/{record_id}", response_model=FortuneRecordSchema)
async def get_fortune_record(
    record_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """获取特定记录详情"""
    record = db.query(FortuneRecord).filter(
        FortuneRecord.id == record_id,
        FortuneRecord.user_id == current_user.id
    ).first()
    
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="记录不存在"
        )
    
    return record

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
