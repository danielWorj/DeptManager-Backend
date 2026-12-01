# Étape 1 : Build (Compilation)
FROM maven:3.9.6-eclipse-temurin-17 AS build
WORKDIR /app

# Copier d'abord le pom.xml pour profiter du cache des dépendances Maven
COPY pom.xml .
RUN mvn -B dependency:go-offline -q || true

# Copier les sources (le front et le RAG sont exclus via .dockerignore)
COPY src ./src

# Compiler le projet et ignorer les tests pour gagner du temps
RUN mvn -B clean package -DskipTests

# Étape 2 : Runtime (Exécution)
FROM eclipse-temurin:17-jre-alpine
WORKDIR /app

# Copier uniquement le fichier .jar généré depuis l'étape précédente
COPY --from=build /app/target/*.jar app.jar

# Le code écrit/lit des fichiers via des chemins relatifs à /app :
#  - src/main/resources/static/notes et /planning (PDF générés)
#  - src/main/resources/templates/deptwebapp/public/assets/file (fichiers uploadés)
COPY src/main/resources/static ./src/main/resources/static
COPY src/main/resources/templates/deptwebapp/public/assets/file ./src/main/resources/templates/deptwebapp/public/assets/file

# Exposer le port par défaut de Spring Boot
EXPOSE 8080

# Lancer l'application
ENTRYPOINT ["java", "-jar", "app.jar"]
