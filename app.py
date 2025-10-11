from tools.card_database_postgres import CardDatabaseTool

db = CardDatabaseTool()
print(db.add_card("Doctor Appointment", "Self", "2025-10-15T09:00:00"))
print(db.list_cards())
print(db.list_expired())
print(db.take_back_card(1))
db.close()
