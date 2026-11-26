import matplotlib.pyplot as plt

t = [1, 2, 3, 4, 5, 6, 7, 8]
s = [0, 3, 8, 15, 24, 35, 48, 63]

plt.plot(t, s, marker="o")
plt.title("Залежність пройденої відстані від часу")
plt.xlabel("t, c")
plt.ylabel("s, м")
plt.grid(True)
plt.show()
