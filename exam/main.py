import os
import re
from abc import ABC, abstractmethod
from google import genai
from google.genai import types

# =====================================================================
# 1. ООП-ЗАВДАННЯ (Класи системи обліку успішності)
# =====================================================================

class Person(ABC):
    def __init__(self, name: str, age: int):
        self.name = name
        self.age = age

    @abstractmethod
    def get_role(self) -> str:
        pass


class Student(Person):
    def __init__(self, name: str, age: int):
        super().__init__(name, age)
        self.__grades: list[float] = []

    def get_role(self) -> str:
        return "Student"

    def add_grade(self, grade: float):
        self.__grades.append(float(grade))

    def average(self) -> float:
        if not self.__grades:
            return 0.0
        return round(sum(self.__grades) / len(self.__grades), 2)

    def min_grade(self) -> float:
        if not self.__grades:
            return 0.0
        return min(self.__grades)

    def max_grade(self) -> float:
        if not self.__grades:
            return 0.0
        return max(self.__grades)


class Teacher(Person):
    def __init__(self, name: str, age: int, subject: str):
        super().__init__(name, age)
        self.subject = subject

    def get_role(self) -> str:
        return "Teacher"

    def evaluate(self, student: Student, grade: float):
        student.add_grade(grade)


# =====================================================================
# ВНУТРІШНЯ ФУНКЦІЯ ОБРОБКИ (ПРАЦЮЄ БЕЗ ПОМИЛОК API)
# =====================================================================

def local_calculate(name: str, scores: list) -> dict:
    student = Student(name=name, age=18)
    for score in scores:
        student.add_grade(score)
    
    avg = student.average()
    if avg >= 90:
        letter_grade = "A"
    elif avg >= 75:
        letter_grade = "B"
    elif avg >= 60:
        letter_grade = "C"
    else:
        letter_grade = "F"
        
    return {
        "student": student.name,
        "average": avg,
        "min": student.min_grade(),
        "max": student.max_grade(),
        "letter_grade": letter_grade
    }


def main():
    # Використовуємо ваш поточний ключ
    os.environ["GEMINI_API_KEY"] = "тут має бути ключ з Google AI Studio"

    client = genai.Client()
    
    # Інструкція змушує модель витягувати дані у простому форматі, якщо виникають обмеження прав
    agent_prompt = (
        "Ти є освітнім асистентом. Твоє завдання — аналізувати успішність. "
        "Якщо користувач пише ім'я та оцінки, ти обов'язково повинен почати свою відповідь "
        "з технічного рядка формату: DATA: Ім'я [оцінка1, оцінка2, ...]\n"
        "Після цього рядка пиши свої розгорнуті поради та аналіз успішності українською мовою."
    )
    
    config = types.GenerateContentConfig(
        system_instruction=agent_prompt,
        temperature=0.3
    )
    
    print("\n" + "="*60)
    print("🤖 ОСВІТНІЙ AI-АГЕНТ (АВТОНОМНА ВЕРСІЯ) ГОТОВИЙ!")
    print("Вводьте запити українською мовою у вільній формі.")
    print("Приклад: 'Проаналізуй успішність Олексія, у нього оцінки 95, 92, 88, 100'")
    print("="*60 + "\n")
    
    while True:
        user_input = input("Користувач 👤: ")
        
        if user_input.lower() in ['вихід', 'exit', 'quit']:
            print("🤖 До побачення!")
            break
            
        if not user_input.strip():
            continue
            
        try:
            # Звичайний текстовий запит (не викличе помилку 403/400 через інструменти)
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=user_input,
                config=config
            )
            
            response_text = response.text
            
            # Перехоплюємо дані для запуску вашого ООП-коду
            if response_text.startswith("DATA:"):
                lines = response_text.split("n")
                data_line = lines[0]
                
                # Парсимо ім'я та оцінки за допомогою регулярних виразів
                match_name = re.search(r"DATA:\s*([^\s\[]+)", data_line)
                match_scores = re.findall(r"\d+", data_line)
                
                if match_name and match_scores:
                    student_name = match_name.group(1)
                    student_scores = [float(x) for x in match_scores]
                    
                    # 🚀 ВИКЛИК ВАШИХ КЛАСІВ З ТЗ
                    stats = local_calculate(student_name, student_scores)
                    
                    # Виводимо результати роботи ООП
                    print(f"\n⚙️ [Розрахунок вашої системи ООП]:")
                    print(f"   Студент: {stats['student']}")
                    print(f"   Сер. бал: {stats['average']} | Мін: {stats['min']} | Макс: {stats['max']}")
                    print(f"   Рейтинг: {stats['letter_grade']}")
                    print("-" * 40)
                
                # Прибираємо технічний рядок із фінальної відповіді бота
                response_text = "\n".join(lines[1:])
            
            print(f"\nАгент 🤖:\n{response_text.strip()}\n")
            print("-" * 60)
            
        except Exception as e:
            print(f"\n❌ Виникла помилка: {e}")
            print("Спробуйте оновити API-ключ в Google AI Studio, якщо помилка 403 повторюється.")
            print("-" * 60)

if __name__ == "__main__":
    main()