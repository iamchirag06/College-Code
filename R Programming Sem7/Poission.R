# Create dataset
data <- data.frame(
  advertising = c(1, 2, 3, 4, 5, 6),
  visits = c(2, 3, 4, 6, 8, 10)
)

# Apply Poisson regression
model <- glm(visits ~ advertising,
              family = poisson,
              data = data)

# Display model summary
summary(model)

# Predict number of visits
new_data <- data.frame(advertising = 7)

prob <- predict(model, new_data,
        type = "response")
print(prob)