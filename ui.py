import streamlit as st
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from models import Noda
from config import DATABASE_URL


engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

st.set_page_config(page_title="Список нод", layout="wide")
st.title("Все ноды в базе данных")

session = SessionLocal()

search_query = st.text_input("Поиск по имени (полное или короткое):").strip().lower()

try:
    nodas = session.execute(select(Noda)).scalars().all()

    if not nodas:
        st.info("Нет данных о нодах в базе.")
    else:
        data = [
            {
                "Telegram ID": n.telegram_id,
                "Noda ID": n.noda_id,
                "Полное имя": n.noda_fullname,
                "Короткое имя": n.noda_shortname,
                "Гео": n.geo,
            }
            for n in nodas
        ]

        if search_query:
            data = [
                item
                for item in data
                if search_query in (item["Полное имя"] or "").lower()
                or search_query in (item["Короткое имя"] or "").lower()
            ]

        if not data:
            st.warning("По вашему запросу ничего не найдено.")
        else:
            st.dataframe(data, width="stretch")

except Exception as e:
    st.error(f"Ошибка при подключении к базе данных: {e}")
finally:
    session.close()
