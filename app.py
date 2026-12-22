
import streamlit as st

st.title("CO2 and CH4 Separation Using Membrane")
st.write("Calculate the required membrane area")

st.header("1. Feed Conditions")

co2 = st.number_input(
    "CO2 concentration (%)",
    min_value=0.0,
    max_value=100.0,
    value=40.0
)

ch4 = st.number_input(
    "CH4 concentration (%)",
    min_value=0.0,
    max_value=100.0,
    value=60.0
)

temperature = st.number_input(
    "Temperature (°C)",
    value=25.0
)

pressure = st.number_input(
    "Feed pressure (atm absolute)",
    min_value=0.01,
    value=5.44
)

flow_rate = st.number_input(
    "Feed flow rate (L/min at feed conditions)",
    min_value=0.001,
    value=10.0
)

st.header("2. Membrane Properties")

co2_perm = st.number_input(
    "CO2 permeability (mol m / m2 s Pa)",
    min_value=1e-12,
    value=1e-12,
    format="%.3e"
)

thickness = st.number_input(
    "Membrane thickness (m)",
    min_value=1e-9,
    value=0.0001,
    format="%.3e"
)

st.header("3. Permeate Conditions")

permeate_pressure = st.number_input(
    "Permeate pressure (atm absolute)",
    min_value=0.001,
    value=1.0
)

recovery = st.number_input(
    "Desired CO2 recovery (%)",
    min_value=0.1,
    max_value=100.0,
    value=90.0
)

if st.button("Calculate Membrane Area"):

    if abs(co2 + ch4 - 100) > 0.01:
        st.error(
            "CO2 and CH4 concentrations must add up to 100%."
        )

    elif pressure <= permeate_pressure:
        st.error(
            "Feed pressure must exceed permeate pressure."
        )

    else:

        # Unit conversion
        T = temperature + 273.15

        P_feed = pressure * 101325
        P_perm = permeate_pressure * 101325

        Q = flow_rate / 1000 / 60  # m3/s

        R = 8.314  # J/(mol K)

        # Total molar feed flow
        n_total = (P_feed * Q) / (R * T)

        # Gas compositions
        y_co2 = co2 / 100
        y_ch4 = ch4 / 100

        # Individual gas flow rates
        n_co2 = n_total * y_co2
        n_ch4 = n_total * y_ch4

        # Feed CO2 partial pressure
        p_co2_feed = y_co2 * P_feed

        # Assume pure CO2 on permeate side
        p_co2_perm = P_perm

        # CO2 pressure difference
        delta_p_co2 = p_co2_feed - p_co2_perm

        if delta_p_co2 <= 0:

            st.error(
                "CO2 driving force is not positive. "
                "Check feed and permeate conditions."
            )

        else:

            # CO2 flux
            flux_co2 = (
                co2_perm / thickness
            ) * delta_p_co2

            # CO2 permeation required
            n_co2_required = (
                n_co2 * recovery / 100
            )

            # Required membrane area
            area = n_co2_required / flux_co2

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
                f"CO2 feed partial pressure: "
                f"{p_co2_feed / 101325:.4f} atm"
            )

            st.write(
                f"CO2 permeate partial pressure: "
                f"{p_co2_perm / 101325:.4f} atm"
            )

            st.write(
                f"CO2 pressure difference: "
                f"{delta_p_co2 / 101325:.4f} atm"
            )

            st.write(
                f"CO2 flux: {flux_co2:.6e} mol/m2/s"
            )

            st.metric(
                "Required membrane area",
                f"{area:.6f} m2"
            )

            st.warning(
                "Preliminary estimate only: This model "
                "assumes pure CO2 on the permeate side "
                "and constant flux. Validate using a "
                "hollow-fibre transport model and "
                "experimental data."
            )
