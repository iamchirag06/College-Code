# Built-in dataset: ToothGrowth (len ~ supp * dose)
data(ToothGrowth)

# Convert dose to factor (it's numeric by default)
ToothGrowth$dose <- as.factor(ToothGrowth$dose)

# 1. Run two-way ANOVA with interaction
model2 <- aov(len ~ supp * dose, data = ToothGrowth)
summary(model2)