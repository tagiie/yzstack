FROM maven:3.9-eclipse-temurin-21 AS build
WORKDIR /work
COPY pom.xml .
RUN mvn -B dependency:go-offline
COPY src/ src/
RUN mvn -B package

FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=build /work/target/shelf.jar /app/shelf.jar
USER 10001:10001
ENTRYPOINT ["java","-jar","/app/shelf.jar"]
