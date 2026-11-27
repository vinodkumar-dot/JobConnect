import pandas as pd
import matplotlib.pyplot as plt
df= pd.read_excel("BCA_DA_dataset.xlsx")
sales=df['sales']
profit=df['profit']
r=sales.corr(profit)
print("Correlation coefficient:",round(r,4))
plt.scatter(sales,profit)
plt.xlabel("sales")
plt.ylabel("profit")
plt.title("sales vs profit")
plt.show()
