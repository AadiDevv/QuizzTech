# =============================================================================
# 🚀 MAKEFILE - QuizTech Backend
# =============================================================================
# 
# Simplifie les commandes de développement et de déploiement
# 
# Usage rapide :
#   make setup    - Configuration initiale complète
#   make start    - Démarrer l'application
#   make test     - Lancer les tests
#   make help     - Afficher l'aide
#
# =============================================================================

.PHONY: help setup start stop restart logs test clean build shell lint format check-docker

# Variables
DOCKER_COMPOSE = $(shell which docker-compose 2>/dev/null || echo "docker compose")
CONTAINER_NAME = quizztech-api-dev

## 📖 Afficher l'aide
help:
	@echo "🚀 QuizTech Backend - Commandes disponibles :"
	@echo ""
	@echo "🔧 Configuration et démarrage :"
	@echo "  make setup     - Configuration initiale complète (recommandé pour les nouveaux utilisateurs)"
	@echo "  make start     - Démarrer l'application en mode développement"
	@echo "  make stop      - Arrêter l'application"
	@echo "  make restart   - Redémarrer l'application"
	@echo ""
	@echo "🐳 Docker :"
	@echo "  make build     - Construire l'image Docker"
	@echo "  make logs      - Afficher les logs en temps réel"
	@echo "  make shell     - Accéder au shell du conteneur"
	@echo ""
	@echo "🧪 Tests et qualité :"
	@echo "  make test      - Lancer les tests unitaires"
	@echo "  make lint      - Vérifier la qualité du code"
	@echo "  make format    - Formater le code automatiquement"
	@echo ""
	@echo "🧹 Maintenance :"
	@echo "  make clean     - Nettoyer les containers et volumes"
	@echo "  make reset     - Reset complet (clean + setup)"
	@echo "  make kill-port - Libérer le port 8000 (en cas de conflit)"
	@echo "  make status    - Status détaillé avec vérifications"
	@echo ""
	@echo "🌐 URLs utiles :"
	@echo "  • API : http://localhost:8000"
	@echo "  • Documentation : http://localhost:8000/docs"
	@echo "  • Santé : http://localhost:8000/health"

## 🔧 Configuration initiale complète
setup: check-docker
	@echo "🎯 Configuration initiale de QuizTech Backend..."
	@chmod +x setup.sh
	@./setup.sh

## 🚀 Démarrer l'application
start: check-docker
	@echo "🚀 Démarrage de l'application..."
	@$(DOCKER_COMPOSE) up -d
	@echo "⏳ Vérification du démarrage..."
	@sleep 3
	@if curl -s -f http://localhost:8000/health > /dev/null 2>&1; then \
		echo "✅ Application démarrée et fonctionnelle !"; \
		echo "🌐 API disponible sur : http://localhost:8000"; \
		echo "📚 Documentation : http://localhost:8000/docs"; \
	else \
		echo "❌ Problème de démarrage détecté"; \
		echo "📋 Logs :"; \
		$(DOCKER_COMPOSE) logs api; \
		exit 1; \
	fi

## 🛑 Arrêter l'application
stop:
	@echo "🛑 Arrêt de l'application..."
	@$(DOCKER_COMPOSE) down
	@echo "✅ Application arrêtée"

## 🔄 Redémarrer l'application
restart: stop start

## 🐳 Construire l'image Docker
build: check-docker
	@echo "🐳 Construction de l'image Docker..."
	@$(DOCKER_COMPOSE) build --no-cache
	@echo "✅ Image construite avec succès"

## 📋 Afficher les logs
logs:
	@echo "📋 Logs en temps réel (Ctrl+C pour arrêter) :"
	@$(DOCKER_COMPOSE) logs -f

## 🔍 Accéder au shell du conteneur
shell:
	@echo "🔍 Accès au shell du conteneur..."
	@docker exec -it $(CONTAINER_NAME) /bin/bash

## 🧪 Lancer les tests
test:
	@echo "🧪 Lancement des tests unitaires..."
	@$(DOCKER_COMPOSE) exec api pytest -v --tb=short
	@echo "✅ Tests terminés"

## 🔍 Tests avec couverture
test-coverage:
	@echo "🧪 Tests avec rapport de couverture..."
	@$(DOCKER_COMPOSE) exec api pytest --cov=src --cov-report=html --cov-report=term
	@echo "📊 Rapport de couverture généré dans htmlcov/"

## 🧹 Nettoyer les containers et volumes
clean:
	@echo "🧹 Nettoyage des containers et volumes..."
	@$(DOCKER_COMPOSE) down -v --remove-orphans
	@docker system prune -f
	@echo "✅ Nettoyage terminé"

## 🔄 Reset complet
reset: clean setup

## 🔌 Libérer le port 8000
kill-port:
	@echo "🔌 Libération du port 8000..."
	@if lsof -Pi :8000 -sTCP:LISTEN > /dev/null 2>&1; then \
		echo "⚠️  Processus utilisant le port 8000 :"; \
		lsof -Pi :8000 -sTCP:LISTEN; \
		echo ""; \
		echo "🛑 Arrêt forcé des processus..."; \
		kill -9 $$(lsof -ti :8000) 2>/dev/null || true; \
		sleep 2; \
		if lsof -Pi :8000 -sTCP:LISTEN > /dev/null 2>&1; then \
			echo "❌ Impossible de libérer le port 8000"; \
		else \
			echo "✅ Port 8000 libéré"; \
		fi; \
	else \
		echo "✅ Port 8000 déjà libre"; \
	fi

## 🔍 Vérifier la qualité du code
lint:
	@echo "🔍 Vérification de la qualité du code..."
	@$(DOCKER_COMPOSE) exec api python -m black --check src/
	@$(DOCKER_COMPOSE) exec api python -m isort --check-only src/
	@$(DOCKER_COMPOSE) exec api python -m mypy src/
	@echo "✅ Vérification terminée"

## 🎨 Formater le code
format:
	@echo "🎨 Formatage automatique du code..."
	@$(DOCKER_COMPOSE) exec api python -m black src/
	@$(DOCKER_COMPOSE) exec api python -m isort src/
	@echo "✅ Code formaté"

## 📊 Status de l'application
status:
	@echo "📊 Status de l'application :"
	@$(DOCKER_COMPOSE) ps
	@echo ""
	@echo "🌐 Test de connectivité :"
	@if curl -s -f http://localhost:8000/health > /dev/null 2>&1; then \
		echo "✅ API accessible et fonctionnelle"; \
		HEALTH_RESPONSE=$$(curl -s http://localhost:8000/health); \
		echo "📋 Health response: $$HEALTH_RESPONSE"; \
	else \
		echo "❌ API non accessible"; \
		if lsof -Pi :8000 -sTCP:LISTEN > /dev/null 2>&1; then \
			echo "⚠️  Le port 8000 est utilisé par :"; \
			lsof -Pi :8000 -sTCP:LISTEN; \
		else \
			echo "🔍 Port 8000 libre - l'application n'est probablement pas démarrée"; \
		fi; \
	fi
	@echo ""
	@echo "🐳 Utilisation des ressources :"
	@docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}" | head -2

## ✅ Vérifier que Docker est installé
check-docker:
	@if ! command -v docker >/dev/null 2>&1; then \
		echo "❌ Docker n'est pas installé. Installez Docker pour continuer."; \
		echo "👉 https://docs.docker.com/get-docker/"; \
		exit 1; \
	fi
	@if ! command -v docker-compose >/dev/null 2>&1 && ! docker compose version >/dev/null 2>&1; then \
		echo "❌ Docker Compose n'est pas disponible. Installez Docker Compose."; \
		exit 1; \
	fi

## 📦 Installer les dépendances localement (développement sans Docker)
install-local:
	@echo "📦 Installation des dépendances Python..."
	@pip install -r requirements.txt
	@echo "✅ Dépendances installées"

## 🚀 Démarrage local (sans Docker)
dev-local:
	@echo "🚀 Démarrage en mode développement local..."
	@cd src && uvicorn main:app --reload --host 0.0.0.0 --port 8000
