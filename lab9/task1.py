import random

salaries = [random.randint(8000, 50000) for _ in range(10)]
with open("salaries.txt", "w", encoding="utf-8") as f:
    for s in salaries:
        f.write(f"{s}\n")

with open("salaries.txt", "r", encoding="utf-8") as f:
    data = [float(line) for line in f if line.strip()]

average = sum(data) / len(data)
above = sum(1 for x in data if x > average)

print("Зарплати:", data)
print(f"Середня зарплата: {average:.2f}")
print(f"Вище середнього: {above}")
