x <- data.frame(
  marks = c(20, 25, 30, 70, 75, 80)
)

set.seed(123)

result <- kmeans(x, centers = 2)

print(result$cluster)
print(result$centers)