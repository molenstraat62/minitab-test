import streamlit as st
import pandas as pd
import plotly.express as px
from data_fetcher import ophalen_doel_woning, genereer_vergelijkings_data

# Zorg ervoor dat dit de allereerste Streamlit call is!
st.set_page_config(page_title="WOZ en Energielabel Vergelijker", layout="wide", page_icon="🏡")

def main():
    st.title("🏡 WOZ en Energielabel Vergelijker")
    st.markdown("Vul de gegevens van een woning in om de actuele **WOZ-waarde** en het **Energielabel** te vergelijken met 50 soortgelijke woningen in dezelfde gemeente.")

    # Zoekbalk sectie
    with st.container():
        st.subheader("Zoek een woning")
        col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
        with col1:
            postcode = st.text_input("Postcode (bijv. 1018DW)")
        with col2:
            huisnummer = st.text_input("Huisnummer")
        with col3:
            toevoeging = st.text_input("Toevoeging", placeholder="Optioneel")
        with col4:
            st.markdown("<br>", unsafe_allow_html=True) # Spacer
            zoeken_btn = st.button("🔎 Zoeken", use_container_width=True)

    # Resultaat weergave
    if zoeken_btn:
        if not postcode or not huisnummer:
            st.error("Vul a.u.b. ten minste een postcode en huisnummer in.")
        else:
            with st.spinner('Adres opzoeken en doelwoning scrapen (dit kan een halve minuut duren)...'):
                doel_woning = ophalen_doel_woning(postcode, huisnummer, toevoeging)

            if niet_gevonden(doel_woning):
                st.error("Geen adres of data gevonden voor deze invoer.")
                return

            toon_doel_woning(doel_woning)

            aantal_referenties = 50
            with st.spinner(f'Live referentiewoningen aan het scrapen via de browser ({aantal_referenties} woningen). Dit kan even duren...'):
                vergelijkings_data = genereer_vergelijkings_data(doel_woning, doel_woning['woonplaats'], aantal_referenties)
                df = verwerk_vergelijkingsdata(doel_woning, vergelijkings_data)

            toon_visualisaties(df)

def niet_gevonden(woning):
    return (woning['adres'].startswith(woning['adres'].split(' ')[0]) and woning['woonplaats'] == 'Onbekend')

def toon_doel_woning(woning):
    st.success(f"Resultaten voor **{woning['adres']}**")

    if woning.get('is_mock'):
        st.info("Let op: Omdat er geen API-sleutel is, zijn de WOZ-waarde en het energielabel voor deze demonstratie automatisch gesimuleerd/gemocked.")

    c1, c2, c3, c4 = st.columns(4)
    # Cast to int to prevent weird formatting errors if they are somehow strings or floats
    woz_waarde = int(woning['woz_waarde'])
    oppervlakte = int(woning['oppervlakte'])
    bouwjaar = int(woning['bouwjaar'])

    c1.metric("WOZ Waarde", f"€ {woz_waarde:,.0f}".replace(",", "."))
    c2.metric("Energielabel", woning['energielabel'])
    c3.metric("Oppervlakte", f"{oppervlakte} m²")
    c4.metric("Bouwjaar", f"{bouwjaar}")

def verwerk_vergelijkingsdata(doel_woning, vergelijking):
    df = pd.DataFrame(vergelijking)
    # Voeg doelwoning toe aan df
    doel_rij = {
        "Adres": "🎯 " + doel_woning['adres'].split(',')[0],
        "Woonplaats": doel_woning['woonplaats'],
        "Oppervlakte (m2)": int(doel_woning['oppervlakte']),
        "Bouwjaar": int(doel_woning['bouwjaar']),
        "WOZ Waarde (€)": int(doel_woning['woz_waarde']),
        "Energielabel": doel_woning['energielabel']
    }

    doel_df = pd.DataFrame([doel_rij])
    doel_df["Type"] = "Doelwoning"
    df["Type"] = "Referentiewoning"
    df = pd.concat([doel_df, df], ignore_index=True)
    return df

def toon_visualisaties(df):
    st.markdown("---")
    st.subheader("📊 Data Visualisaties")

    tab1, tab2, tab3 = st.tabs(["Spreidingsdiagram", "Tabel (Top 50)", "Verdeling"])

    with tab1:
        st.write("Vergelijk WOZ Waarde vs Oppervlakte. Uw woning wordt in een andere kleur weergegeven.")
        fig_scatter = px.scatter(
            df,
            x="Oppervlakte (m2)",
            y="WOZ Waarde (€)",
            color="Type",
            hover_name="Adres",
            hover_data=["Bouwjaar", "Energielabel"],
            color_discrete_map={"Doelwoning": "#ef553b", "Referentiewoning": "#636efa"},
            size="Oppervlakte (m2)",
            size_max=20
        )
        # Update layout om € tekens in de y-as te laten zien
        fig_scatter.update_layout(yaxis_tickprefix="€", yaxis_tickformat=",.0f")
        st.plotly_chart(fig_scatter, use_container_width=True)

    with tab2:
        st.write("De geselecteerde woning (bovenaan) en de 50 referentiewoningen.")
        st.dataframe(df, use_container_width=True, hide_index=True)

    with tab3:
        colA, colB = st.columns(2)
        with colA:
            st.write("**Verdeling Energielabels in gemeente**")
            label_counts = df['Energielabel'].value_counts().reset_index()
            label_counts.columns = ['Energielabel', 'Aantal']
            # Sort labels A to G
            order = ["A++++", "A+++", "A++", "A+", "A", "B", "C", "D", "E", "F", "G"]
            label_counts['sort_index'] = label_counts['Energielabel'].apply(lambda x: order.index(x) if x in order else 99)
            label_counts = label_counts.sort_values('sort_index')

            fig_bar = px.bar(label_counts, x="Energielabel", y="Aantal", color="Energielabel",
                             color_discrete_sequence=px.colors.sequential.Plotly3)
            fig_bar.update_layout(showlegend=False)
            st.plotly_chart(fig_bar, use_container_width=True)

        with colB:
            st.write("**Histogram WOZ Waarden**")
            fig_hist = px.histogram(df, x="WOZ Waarde (€)", nbins=15, color_discrete_sequence=["#00b4d8"])
            fig_hist.update_layout(xaxis_tickprefix="€", xaxis_tickformat=",.0f")
            st.plotly_chart(fig_hist, use_container_width=True)

if __name__ == "__main__":
    main()
