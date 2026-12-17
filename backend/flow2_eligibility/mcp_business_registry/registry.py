from flow2_eligibility.mcp_business_registry.schemas import (
    EnterpriseCategory,
    UdyamBusinessProfile,
)

_SAMPLE_BUSINESSES: dict[str, UdyamBusinessProfile] = {
    "UDYAM-JH-02-0014821": UdyamBusinessProfile(
        udyam_number="UDYAM-JH-02-0014821",
        business_name="Bokaro Precision Fabworks Pvt Ltd",
        enterprise_category="Small",
        nic_code="2599",
        sector="Manufacturing",
        state="Jharkhand",
        district="Bokaro",
        investment_inr=42_500_000.0,
        annual_turnover_inr=185_000_000.0,
        employee_count=34,
        women_owned=False,
        sc_st_owned=False,
        export_oriented=True,
        active_gst_and_udyam=True,
    ),
    "UDYAM-BR-01-0029104": UdyamBusinessProfile(
        udyam_number="UDYAM-BR-01-0029104",
        business_name="Mithila Agro Tech & Pack",
        enterprise_category="Micro",
        nic_code="1079",
        sector="Food Processing",
        state="Bihar",
        district="Patna",
        investment_inr=6_800_000.0,
        annual_turnover_inr=24_000_000.0,
        employee_count=12,
        women_owned=True,
        sc_st_owned=False,
        export_oriented=False,
        active_gst_and_udyam=True,
    ),
    "UDYAM-MH-18-0088412": UdyamBusinessProfile(
        udyam_number="UDYAM-MH-18-0088412",
        business_name="Deccan Green Textiles",
        enterprise_category="Medium",
        nic_code="1312",
        sector="Textiles",
        state="Maharashtra",
        district="Pune",
        investment_inr=190_000_000.0,
        annual_turnover_inr=920_000_000.0,
        employee_count=115,
        women_owned=False,
        sc_st_owned=True,
        export_oriented=True,
        active_gst_and_udyam=True,
    ),
}


def get_business_by_udyam(udyam_number: str) -> UdyamBusinessProfile | None:
    normalized = udyam_number.strip().upper()
    return _SAMPLE_BUSINESSES.get(normalized)


def list_businesses(
    *,
    state: str | None = None,
    enterprise_category: EnterpriseCategory | None = None,
) -> list[UdyamBusinessProfile]:
    results = list(_SAMPLE_BUSINESSES.values())
    if state:
        results = [b for b in results if b.state.lower() == state.strip().lower()]
    if enterprise_category:
        results = [b for b in results if b.enterprise_category == enterprise_category]
    return results