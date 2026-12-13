# Create dataset
data <- data.frame(
  hours = c(1, 2, 3, 4, 5),
  marks = c(40, 50, 60, 70, 80)
)

# Apply simple linear regression
model <- lm(marks ~ hours, data = data)

# Display model
summary(model)

# Predict marks
predict(model, data.frame(hours = 6))

# Plot regression line
plot(data$hours, data$marks,
     main = "Simple Linear Regression",
     xlab = "Study Hours",
     ylab = "Marks")

abline(model, col = "red")