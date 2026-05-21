# ---- Build stage ----
FROM maven:3.9-eclipse-temurin-17 AS build
WORKDIR /build

# Resolve dependencies first for better layer caching
COPY pom.xml .
RUN mvn dependency:go-offline -B

# Then build
COPY src ./src
RUN mvn package -DskipTests -B

# ---- Runtime stage ----
FROM eclipse-temurin:17-jre-alpine
WORKDIR /app

COPY --from=build /build/target/*.jar app.jar

EXPOSE 8080

# -Duser.timezone=UTC is a belt-and-suspenders backup to TimeZone.setDefault() in main()
ENTRYPOINT ["java", "-Duser.timezone=UTC", "-jar", "/app/app.jar"]