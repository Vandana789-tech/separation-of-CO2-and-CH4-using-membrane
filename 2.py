
import streamlit as st

st.title("CO2 and CH4 Separation Using Membrane")
st.write("Calculate the required membrane area")

st.header("1. Feed Conditions")

co2 = st.number_input(
    "CO2 concentration (%)", min_value=0.0,
    max_value=100.0, value=40.0
)

ch4 = st.number_input(
    "CH4 concentration (%)", min_value=0.0,
    max_value=100.0, value=60.0
)

temperature = st.number_input(
    "Temperature (°C)", value=25.0
)

pressure = st.number_input(
    "Feed pressure (atm absolute)", min_value=0.01,
    value=5.44
)

flow_rate = st.number_input(
    "Feed flow rate (L/min at feed conditions)",
    min_value=0.001, value=10.0
)

st.header("2. Membrane Properties")

co2_perm = st.number_input(
    "CO2 permeability (mol m / m2 s Pa)",
    min_value=0.000000000001, value=1e-12,
    format="%.3e"
)

ch4_perm = st.number_input(
    "CH4 permeability (mol m / m2 s Pa)",
    min_value=0.0,
    value=1e-14,
    format="%.3e"
)

thickness = st.number_input(
    "Membrane thickness (m)",
    min_value=0.000000001, value=0.0001,
    format="%.3e"
)

st.header("3. Permeate Conditions")

permeate_pressure = st.number_input(
    "Permeate pressure (atm absolute)",
    min_value=0.001, value=1.0
)

permeate_co2 = st.number_input(
    "Permeate CO2 concentration (%)",
    min_value=0.0, max_value=100.0,
    value=80.0
)

recovery = st.number_input(
    "Desired CO2 recovery (%)",
    min_value=0.1, max_value=100.0,
    value=90.0
)

if st.button("Calculate Membrane Area"):

    if abs(co2 + ch4 - 100) > 0.01:
        st.error("CO2 and CH4 concentrations must add up to 100%.")
    elif pressure <= permeate_pressure:
        st.error("Feed pressure must exceed permeate pressure.")
    elif permeate_co2 <= 0:
        st.error("Permeate CO2 concentration must be positive.")
    else:

        # Unit conversion
        T = temperature + 273.15

        P_feed = pressure * 101325
        P_perm = permeate_pressure * 101325

        Q = flow_rate / 1000 / 60  # m3/s

        R = 8.314  # J/(mol K)

        # Total molar feed flow
        n_total = (P_feed * Q) / (R * T)

        # Individual gas flow rates
        y_co2 = co2 / 100
        y_ch4 = ch4 / 100

        n_co2 = n_total * y_co2
        n_ch4 = n_total * y_ch4

        # Feed partial pressures
        p_co2_feed = y_co2 * P_feed
        p_ch4_feed = y_ch4 * P_feed

        # Permeate partial pressures
        p_co2_perm = (
            permeate_co2 / 100
        ) * P_perm

        # CO2 pressure difference
        delta_p_co2 = p_co2_feed - p_co2_perm

        if delta_p_co2 <= 0:
            st.error("CO2 driving force is not positive.")
        else:

            # CO2 flux
            flux_co2 = (
                co2_perm / thickness
            ) * delta_p_co2

            # CO2 permeation required
            n_co2_required = n_co2 * recovery / 100

            # Required membrane area
            area = n_co2_required / flux_co2

            # Methane feed partial pressure
            p_ch4_perm = (
                1 - permeate_co2 / 100
            ) * P_perm

            delta_p_ch4 = p_ch4_feed - p_ch4_perm

            flux_ch4 = (
                ch4_perm / thickness
            ) * delta_p_ch4

            st.success("Calculation completed!")

            st.subheader("Results")

            st.write(
                f"Total molar flow: {n_total:.6f} mol/s"
            )

            st.write(
                f"CO2 feed flow: {n_co2:.6f} mol/s"
            )

            st.write(
                f"CH4 feed flow: {n_ch4:.6f} mol/s"
            )

            st.write(
                f"CO2 partial pressure: "
                f"{p_co2_feed / 101325:.4f} atm"
            )

            st.write(
                f"CO2 pressure difference: "
                f"{delta_p_co2 / 101325:.4f} atm"
            )

            st.write(
                f"CO2 flux: {flux_co2:.6e} mol/m2/s"
            )

            st.write(
                f"CH4 flux: {flux_ch4:.6e} mol/m2/s"
            )

            st.metric(
                "Required membrane area",
                f"{area:.6f} m2"
            )

            st.warning(
                "Preliminary estimate only: this model "
                "assumes constant flux and representative "
                "pressure differences. Validate using a "
                "hollow-fibre transport model and experimental data."
            )
