students <- data.frame(
    id = c(1, 2, 3, 4), # nolint
    name = c("Aman", "Rahul", "Priya", "Sakshi")
)
print(students)

marks <- data.frame(
    id = c(1, 2, 3, 5),   #nolint
    marks = c(81, 90, 75, 63)
)
print(marks)
result <- merge(students, marks, by = "id")
print(result)
result1 <- merge(students, marks, all = TRUE)
print(result1)
result2 <- merge(students, marks, all.x = TRUE)
print(result2)
result3 <- merge(students, marks, all.y = TRUE)
print(result3)