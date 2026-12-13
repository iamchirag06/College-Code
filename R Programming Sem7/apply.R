
#apply() Function
m <- matrix(1:9, nrow = 3)
print(m)

w1 <- apply(m, 1, sum)
w2 <- apply(m, 2, sum)

print(w1)
print(w2)

#lapply() Function
m <- list(a = 1:3, b = 4:6, c = 7:9)
result <- lapply(m, sum)
print(result)
