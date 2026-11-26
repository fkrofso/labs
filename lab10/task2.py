import numpy as np
import matplotlib.pyplot as plt

x = np.linspace(-3, 3, 400)

plt.plot(x, x ** 3, label="y = x³")
plt.plot(x, x, label="y = x")
plt.title("Графіки y = x³ та y = x")
plt.xlabel("x")
plt.ylabel("y")
plt.ylim(-30, 30)
plt.axhline(0, color="black", linewidth=0.8)
plt.axvline(0, color="black", linewidth=0.8)
plt.grid(True)
plt.legend()
plt.show()
