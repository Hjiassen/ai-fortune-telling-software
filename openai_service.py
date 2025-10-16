import openai
from typing import Dict, List
from config import settings

class OpenAIService:
    """OpenAI 服务类"""
    
    def __init__(self):
        self.api_key = settings.OPENAI_API_KEY
        self.base_url = settings.OPENAI_BASE_URL
        self.analysis_model = settings.OPENAI_ANALYSIS_MODEL
        self.consultation_model = settings.OPENAI_MODEL
        self.client = None
        if self.api_key and self.api_key.strip():
            try:
                print(f"API Key: {self.api_key}")
                print(f"Base URL: {self.base_url}")
                print(f"Analysis Model: {self.analysis_model}")
                print(f"Consultation Model: {self.consultation_model}")
                self.client = openai.OpenAI(base_url=self.base_url, api_key=self.api_key)
            except Exception as e:
                print(f"OpenAI 客户端初始化失败: {e}")
                self.client = None
    
    async def analyze_bazi(self, bazi_data: Dict[str, str], five_elements: Dict[str, int], 
                          birth_info: Dict[str, int]) -> str:
        """使用 OpenAI 分析生辰八字"""
        
        if not self.client:
            return self._get_default_analysis(bazi_data, five_elements, birth_info)
        print('构建提示词')
        # 构建提示词
        prompt = self._build_analysis_prompt(bazi_data, five_elements, birth_info)
        print(prompt)
        try:
            response = self.client.chat.completions.create(
                model=self.analysis_model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一位精通中国传统命理学的专家，擅长分析生辰八字。请根据提供的八字信息，给出专业、详细且富有启发性的命理分析。"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"OpenAI 聊天请求失败: {e}")
            return self._get_default_analysis(bazi_data, five_elements, birth_info)
    
    def _build_analysis_prompt(self, bazi_data: Dict[str, str], five_elements: Dict[str, int], 
                              birth_info: Dict[str, int]) -> str:
        """构建分析提示词"""
        
        prompt = f"""
请分析以下生辰八字信息，并使用 Markdown 格式输出：

出生时间：{birth_info['year']}年{birth_info['month']}月{birth_info['day']}日{birth_info['hour']}时{birth_info['minute']}分

四柱八字：
- 年柱：{bazi_data['year_pillar']}
- 月柱：{bazi_data['month_pillar']}
- 日柱：{bazi_data['day_pillar']}
- 时柱：{bazi_data['hour_pillar']}

五行分布：
- 木：{five_elements['木']}个
- 火：{five_elements['火']}个
- 土：{five_elements['土']}个
- 金：{five_elements['金']}个
- 水：{five_elements['水']}个

请使用 Markdown 格式，从以下几个方面进行分析：

## 五行平衡分析
## 性格特点分析
## 事业运势分析
## 感情婚姻分析
## 健康运势分析
## 财运分析
## 总体运势建议

要求：
1. 使用 Markdown 格式，包含标题、列表、粗体等
2. 用通俗易懂的语言，结合传统文化智慧
3. 给出积极正面的建议
4. 每个部分都要有具体的内容
5. 适当使用 **粗体** 和 *斜体* 强调重点
"""
        return prompt
    
    def _get_default_analysis(self, bazi_data: Dict[str, str], five_elements: Dict[str, int], 
                             birth_info: Dict[str, int]) -> str:
        """获取默认分析（当 OpenAI 不可用时）"""
        balance_status = '平衡' if max(five_elements.values()) - min(five_elements.values()) <= 1 else '不平衡'
        
        return f"""# 您的生辰八字分析

## 基本信息
**出生时间**：{birth_info['year']}年{birth_info['month']}月{birth_info['day']}日{birth_info['hour']}时{birth_info['minute']}分

## 四柱八字
- **年柱**：{bazi_data['year_pillar']}
- **月柱**：{bazi_data['month_pillar']}
- **日柱**：{bazi_data['day_pillar']}
- **时柱**：{bazi_data['hour_pillar']}

## 五行分布
- **木**：{five_elements['木']}个
- **火**：{five_elements['火']}个
- **土**：{five_elements['土']}个
- **金**：{five_elements['金']}个
- **水**：{five_elements['水']}个

## 基础分析
根据传统命理学，您的八字组合显示出独特的性格特征和运势走向。五行分布相对**{balance_status}**，这会影响您的性格发展和人生轨迹。

## 建议
1. **保持积极乐观的心态**
2. **注重五行平衡的调节**
3. **根据自身特点选择发展方向**
4. **多行善事，积累福德**

> **注意**：此分析基于传统命理学原理，仅供参考娱乐，不应作为人生决策的唯一依据。
"""
    
    async def generate_fortune_advice(self, bazi_data: Dict[str, str], question: str) -> str:
        """生成命理咨询建议"""
        
        if not self.client:
            return f"关于您的问题：{question}\n\n很抱歉，AI 咨询功能暂时不可用。请检查 OpenAI API 配置或稍后再试。"
        
        prompt = f"""
基于以下八字信息：
年柱：{bazi_data['year_pillar']}
月柱：{bazi_data['month_pillar']}
日柱：{bazi_data['day_pillar']}
时柱：{bazi_data['hour_pillar']}

用户问题：{question}

请作为命理专家，结合八字信息给出专业的建议和指导。
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.consultation_model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一位资深的命理咨询师，请根据八字信息为用户提供专业、实用的建议。"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=800,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"AI 咨询暂时不可用，请稍后再试。错误信息：{str(e)}"
