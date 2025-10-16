from datetime import datetime
from typing import Dict, Tuple
import lunardate

class BaziCalculator:
    """生辰八字计算器 - 使用纯 Python 实现"""
    
    # 天干
    HEAVENLY_STEMS = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
    
    # 地支
    EARTHLY_BRANCHES = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]
    
    # 五行
    FIVE_ELEMENTS = {
        "甲": "木", "乙": "木", "丙": "火", "丁": "火", "戊": "土", "己": "土",
        "庚": "金", "辛": "金", "壬": "水", "癸": "水",
        "子": "水", "丑": "土", "寅": "木", "卯": "木", "辰": "土", "巳": "火",
        "午": "火", "未": "土", "申": "金", "酉": "金", "戌": "土", "亥": "水"
    }
    
    # 生肖
    ZODIAC_ANIMALS = ["鼠", "牛", "虎", "兔", "龙", "蛇", "马", "羊", "猴", "鸡", "狗", "猪"]
    
    def __init__(self):
        # 使用 lunardate 库进行农历转换
        pass
    
    def calculate_year_pillar(self, year: int) -> str:
        """计算年柱 - 使用纯 Python 算法"""
        # 以 1984 年甲子年为基准
        base_year = 1984
        offset = (year - base_year) % 60
        stem_index = offset % 10
        branch_index = offset % 12
        return self.HEAVENLY_STEMS[stem_index] + self.EARTHLY_BRANCHES[branch_index]
    
    def calculate_month_pillar(self, year: int, month: int, day: int = 15) -> str:
        """计算月柱 - 使用纯 Python 算法（基于节气）"""
        year_stem = self.calculate_year_pillar(year)[0]
        year_stem_index = self.HEAVENLY_STEMS.index(year_stem)
        
        # 月干推算规则（正确的口诀）
        # 甲己之年丙作首，乙庚之年戊为头，丙辛之年庚寅上，丁壬壬寅顺水流，戊癸之年甲寅起
        # 天干索引：甲=0,乙=1,丙=2,丁=3,戊=4,己=5,庚=6,辛=7,壬=8,癸=9
        month_stem_rules = {
            0: 2, 5: 2,  # 甲己之年丙作首（甲=0,己=5，正月丙=2）
            1: 4, 6: 4,  # 乙庚之年戊为头（乙=1,庚=6，正月戊=4）
            2: 6, 7: 6,  # 丙辛之年庚寅上（丙=2,辛=7，正月庚=6）
            3: 8, 8: 8,  # 丁壬壬寅顺水流（丁=3,壬=8，正月壬=8）
            4: 0, 9: 0   # 戊癸之年甲寅起（戊=4,癸=9，正月甲=0）
        }
        
        # 简化的节气判断（基于月份，实际应用中应使用精确的节气日期）
        # 这里使用近似方法：每个月的15日作为该月节气的代表
        if month == 1:
            if day < 6:  # 小寒之前
                month_branch_index = 11  # 丑月
                month_offset = 11
            else:  # 小寒之后
                month_branch_index = 2   # 寅月
                month_offset = 0
        elif month == 2:
            month_branch_index = 2   # 寅月
            month_offset = 0
        elif month == 3:
            month_branch_index = 3   # 卯月
            month_offset = 1
        elif month == 4:
            month_branch_index = 4   # 辰月
            month_offset = 2
        elif month == 5:
            month_branch_index = 5   # 巳月
            month_offset = 3
        elif month == 6:
            month_branch_index = 6   # 午月
            month_offset = 4
        elif month == 7:
            month_branch_index = 7   # 未月
            month_offset = 5
        elif month == 8:
            month_branch_index = 8   # 申月
            month_offset = 6
        elif month == 9:
            month_branch_index = 9   # 酉月
            month_offset = 7
        elif month == 10:
            month_branch_index = 10  # 戌月
            month_offset = 8
        elif month == 11:
            month_branch_index = 11  # 亥月
            month_offset = 9
        else:  # month == 12
            month_branch_index = 0   # 子月
            month_offset = 10
        
        # 月干计算：年干对应的起始月干 + 月份偏移
        month_stem_index = (month_stem_rules[year_stem_index] + month_offset) % 10
        
        return self.HEAVENLY_STEMS[month_stem_index] + self.EARTHLY_BRANCHES[month_branch_index]
    
    def calculate_day_pillar(self, year: int, month: int, day: int) -> str:
        """计算日柱 - 使用纯 Python 算法"""
        date = datetime(year, month, day)
        base_date = datetime(1900, 1, 1)
        days_diff = (date - base_date).days
        
        # 1900年1月1日为甲戌日
        base_stem_index = 0  # 甲
        base_branch_index = 10  # 戌
        
        stem_index = (base_stem_index + days_diff) % 10
        branch_index = (base_branch_index + days_diff) % 12
        
        return self.HEAVENLY_STEMS[stem_index] + self.EARTHLY_BRANCHES[branch_index]
    
    def calculate_hour_pillar(self, day_stem: str, hour: int) -> str:
        """计算时柱 - 使用纯 Python 算法"""
        day_stem_index = self.HEAVENLY_STEMS.index(day_stem[0])
        
        # 时干推算规则：甲己还加甲，乙庚丙作初，丙辛从戊起，丁壬庚子居，戊癸何处发，壬子是真途
        hour_stem_rules = {
            0: 0, 1: 0,  # 甲己还加甲
            2: 2, 3: 2,  # 乙庚丙作初
            4: 4, 5: 4,  # 丙辛从戊起
            6: 6, 7: 6,  # 丁壬庚子居
            8: 8, 9: 8   # 戊癸壬子发
        }
        
        # 时辰对应地支
        hour_branch_map = {
            23: 0, 0: 0,   # 子时
            1: 1, 2: 1,    # 丑时
            3: 2, 4: 2,    # 寅时
            5: 3, 6: 3,    # 卯时
            7: 4, 8: 4,    # 辰时
            9: 5, 10: 5,   # 巳时
            11: 6, 12: 6,  # 午时
            13: 7, 14: 7,  # 未时
            15: 8, 16: 8,  # 申时
            17: 9, 18: 9,  # 酉时
            19: 10, 20: 10, # 戌时
            21: 11, 22: 11  # 亥时
        }
        
        # 处理边界情况
        if hour not in hour_branch_map:
            hour = 0  # 默认子时
        
        hour_stem_index = (hour_stem_rules[day_stem_index] + hour_branch_map[hour]) % 10
        hour_branch_index = hour_branch_map[hour]
        
        return self.HEAVENLY_STEMS[hour_stem_index] + self.EARTHLY_BRANCHES[hour_branch_index]
    
    def calculate_bazi(self, year: int, month: int, day: int, hour: int) -> Dict[str, str]:
        """计算完整的生辰八字"""
        year_pillar = self.calculate_year_pillar(year)
        month_pillar = self.calculate_month_pillar(year, month, day)
        day_pillar = self.calculate_day_pillar(year, month, day)
        hour_pillar = self.calculate_hour_pillar(day_pillar[0], hour)
        
        return {
            "year_pillar": year_pillar,
            "month_pillar": month_pillar,
            "day_pillar": day_pillar,
            "hour_pillar": hour_pillar
        }
    
    def get_five_elements_analysis(self, bazi: Dict[str, str]) -> Dict[str, int]:
        """分析五行分布"""
        elements_count = {"木": 0, "火": 0, "土": 0, "金": 0, "水": 0}
        
        for pillar in bazi.values():
            for char in pillar:
                if char in self.FIVE_ELEMENTS:
                    element = self.FIVE_ELEMENTS[char]
                    elements_count[element] += 1
        
        return elements_count
    
    def get_zodiac_animal(self, year: int) -> str:
        """获取生肖"""
        return self.ZODIAC_ANIMALS[(year - 1900) % 12]
