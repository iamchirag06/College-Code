# Create dataset
data <- data.frame(
  hours = c(1, 2, 3, 4, 5, 6, 7, 8),
  result = c(0, 0, 0, 0, 1, 1, 1, 1)
)

# Apply logistic regression
model <- glm(result ~ hours, family = binomial, data = data)

# Display model summary
summary(model)

# Predict probability
new_data <- data.frame(hours = 6)

prob <- predict(model, new_data,
                type = "response")

print(prob)

# Classification
ifelse(prob >= 0.5, 1, 0)