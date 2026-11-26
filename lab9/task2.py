sample = """Іваненко І.І.;Бухгалтерія;18000
Петренко П.П.;ІТ;45000
Сидоренко С.С.;ІТ;38000
Коваленко К.К.;Відділ кадрів;20000
Шевченко Т.Г.;Бухгалтерія;22000
Бондаренко Б.Б.;ІТ;52000
"""
with open("workers.txt", "w", encoding="utf-8") as f:
    f.write(sample)

workers = []
with open("workers.txt", "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line:
            name, dept, salary = line.split(";")
            workers.append((name, dept, float(salary)))

department = input("Введіть відділ: ").strip()
found = [w for w in workers if w[1].lower() == department.lower()]

if found:
    for name, _, salary in found:
        print(f"{name} — {salary:.2f}")
    print(f"Середній оклад: {sum(w[2] for w in found) / len(found):.2f}")
else:
    print("Відділ не знайдено")
