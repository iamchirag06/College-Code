# Install package
install.packages("caret")
library(caret)

# Create dataset
data <- data.frame(
  hours = c(1, 2, 3, 4, 5, 6, 7, 8),
  marks = c(35, 40, 50, 55, 65, 70, 75, 85)
)

# Set 5-fold cross validation
control <- trainControl(
  method = "cv",
  number = 5
)

# Train model
model <- train(
  marks ~ hours,
  data = data,
  method = "lm",
  trControl = control
)

# Display results
print(model)