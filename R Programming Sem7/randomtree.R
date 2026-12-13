# Install and load package
install.packages("randomForest")
library(randomForest)

# Create Random Forest model
model <- randomForest(
  Species ~ .,
  data = iris,
  ntree = 100
)

# Display model
print(model)

# Prediction
pred <- predict(model, iris)

# Confusion matrix
table(Actual = iris$Species,
      Predicted = pred)