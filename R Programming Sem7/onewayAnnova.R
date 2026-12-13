# Student marks
marks <- c(60, 65, 70,
           70, 75, 80,
           80, 85, 90)

# Teaching methods
method <- factor(rep(c("A", "B", "C"), each = 3))

# Create data frame
data <- data.frame(marks, method)
model <- aov(marks ~ method, data = data)
print(summary(model))