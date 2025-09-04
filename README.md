# Mini E-Commerce Backend GraphQL con Django

Progetto demo, dimostrativo di **mini e-commerce**, sviluppato con **Django** come backend e **PostgreSQL** come database, containerizzati tramite Docker Compose.  
L'obiettivo e' mostrare un'architettura modulare con **GraphQL (Graphene)**, con API sicure e pronte per essere consumate da un frontend separato come per esempio Nextjs.
Inizialmente avevo pensato di strutturare il progetto in microservizi, ma per semplicità ho optato per una semplice modalità "decoupled".


## Funzionalità 
- Backend in Django API GraphQL/REST
- Database PostgreSQL con persistenza su volume Docker
- Configurazione via `.env`
- Avvio semplice con `docker compose`

---

## Requisiti
- [Docker](https://www.docker.com/) >= 20.x  
- [Docker Compose](https://docs.docker.com/compose/) >= v2.x  
- Git


---

# Setup del progetto

1. **Clona il repository**
   
   git clone https://github.com/devfab-git/mini-ecommerce.git
   cd mini-ecommerce

2. **Avvia i container**

   docker compose up --build

3. **Applica le migrazioni**
   entra nel container:
   
    docker exec -it prova_mini_ecommerce_be bash

    ed applica la migration de DB:
    
    python mangage.py migrate

4. **Crea un superuser (admin)**

    Dall'interno del container BE:

    python manage.py createsuperuser

5. **Accedi agli endpoint Django**

    - Admin: http://localhost/admin:8008      --->  da qui puoi aggiungere categorie, prodotti ecc
    - Api GraphQL: http://localhost/graphql:8008   --->  da qui puoi testare le query e le mutations





## Struttura delle App principali

### 1. **Product**
- Gestisce il catalogo dei prodotti.
- Ogni prodotto ha attributi base: nome, descrizione, prezzo, disponibilità , categoria.
- Espone le **query GraphQL**:
  - `allProducts`: restituisce tutti i prodotti.
  - `product(id: ID!)`: restituisce un singolo prodotto.
- Solo alcuni campi sensibili (es. inventario) sono visibili solo ad utenti autenticati.

---

### 2. **Cart**
- Gestisce il carrello utente.
- Funzionalità  principali:
  - Aggiungere, aggiornare o rimuovere prodotti dal carrello.
  - Calcolare il totale dell'ordine.
- Espone **mutations GraphQL**:
  - `addToCart(productId: ID!, quantity: Int!)`
  - `updateCartItem(cartItemId: ID!, quantity: Int!)`
  - `removeFromCart(cartItemId: ID!)`
- Tutte le mutations richiedono **utente autenticato**.

---

### 3. **Order**
- Gestisce la creazione e gestione degli ordini.
- Funzionalità principali:
  - Creazione ordine a partire dal carrello (`createOrder` mutation).
  - Aggiornamento dello stato dellàordine (`updateOrderStatus` mutation).
  - Associazione dell'ordine all'utente.
- Alcune query e mutations sono riservate ad **amministratori** (es. visualizzare tutti gli ordini).

---

### 4. **User / Account**
- Gestione utenti tramite Django `auth`integrata con `JWT`.
- Funzionalità  principali:
  - Registrazione, login e logout.
  - Modifica dati personali.
  - Visualizzazione cronologia ordini.
- Espone **query e mutations GraphQL**:
  - `me`: restituisce informazioni sull'utente corrente (richiede token valido).
  - `updateProfile`: permette di aggiornare il profilo (solo con token valido).

---

### 5. **API GraphQL con JWT**

Tutte le app principali (`Product`, `Cart`, `Order`, `User`) espongono **query e mutations GraphQL** tramite **Graphene-Django**.  
L'autenticazione avviene tramite **JWT**, quindi per accedere alle operazioni protette è necessario inviare un token valido nell'header `Authorization`.






 # TO DO

 ## Collegare il FE Nextjs + Apollo Client


