# Veilleuse Intelligente et Alarme de Porte
 
## But du projet
Concevoir un système embarqué autonome sur **Arduino Nano ESP32** capable d'éclairer une pièce automatiquement selon la noirceur ou de sécuriser l'accès d'une porte grâce à une alarme sonore et visuelle.
 
## Description
Ce prototype combine deux fonctions utiles dans un même boîtier :
* **Mode Veilleuse :** Un capteur de lumière mesure la luminosité ambiante et ajuste progressivement l'intensité d'une DEL (via PWM) pour offrir un éclairage doux dès qu'il fait sombre.
* **Mode Alarme :** Un capteur magnétique surveille l'ouverture d'une porte et déclenche un buzzer ainsi qu'un clignotement lumineux en cas d'intrusion.
 
Un bouton-poussoir permet de changer de mode à tout moment, tandis qu'un écran OLED affiche en temps réel l'état du système et les alertes d'erreur.

##Intelligence artificiel
L'inteligence artificiel Gemini a été utilisé pour les codes de base de l'équipement complet.