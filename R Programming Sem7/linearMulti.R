# Create dataset
data <- data.frame(
  hours = c(2, 3, 4, 5, 6),
  attendance = c(60, 70, 75, 85, 90),
  assignment = c(50, 60, 70, 80, 90),
  marks = c(45, 55, 65, 75, 85)
)

# Apply multiple linear regression
model <- lm(marks ~ hours + attendance + assignment,
            data = data)

# Display model summary
summary(model)

# Predict marks
new_data <- data.frame(
  hours = 7,
  attendance = 95,
  assignment = 95
)

predict(model, new_data)