import math
from datetime import datetime
from pytz import timezone

# Constants
SOLAR_CONSTANT = 1361  # W/m² at top of atmosphere
BUENOS_AIRES_LAT = -34.6037  # degrees (negative for southern hemisphere)
BUENOS_AIRES_LON = -58.3816  # degrees

def calculate_solar_energy_per_m2(day_of_year: int, hour_of_day: float, 
                                   cloud_cover: float = 0.0) -> float:
    """
    Calculate solar irradiance (W/m²) for Buenos Aires.
    
    Args:
        day_of_year: Day of year (1-365)
        hour_of_day: Hour of day in local time (0-24)
        cloud_cover: Cloud coverage factor (0.0 = clear, 1.0 = fully cloudy)
    
    Returns:
        Solar irradiance in W/m²
    """
    # Convert to radians
    lat_rad = math.radians(BUENOS_AIRES_LAT)
    lon_rad = math.radians(BUENOS_AIRES_LON)
    
    # Calculate declination angle (solar declination)
    declination = 23.44 * math.sin(math.radians((day_of_year - 81) * 360 / 365))
    declination_rad = math.radians(declination)
    
    # Calculate hour angle (15 degrees per hour from solar noon)
    # Accounting for equation of time and longitude
    equation_of_time = 229.18 * (0.000075 + 0.001868 * math.cos(math.radians(day_of_year * 360 / 365))
                                 - 0.032077 * math.sin(math.radians(day_of_year * 360 / 365)))
    
    solar_time = hour_of_day + (BUENOS_AIRES_LON / 15) + equation_of_time / 60
    hour_angle = (solar_time - 12) * 15  # degrees
    hour_angle_rad = math.radians(hour_angle)
    
    # Calculate solar altitude angle (elevation above horizon)
    sin_altitude = (math.sin(lat_rad) * math.sin(declination_rad) +
                    math.cos(lat_rad) * math.cos(declination_rad) * math.cos(hour_angle_rad))
    
    altitude_rad = math.asin(max(0, sin_altitude))  # Clamp to 0 (sun below horizon)
    
    # Calculate air mass (thickness of atmosphere the sunlight passes through)
    if sin_altitude <= 0:
        return 0.0  # Sun is below horizon
    
    air_mass = 1 / sin_altitude
    
    # Calculate atmospheric transmittance (simplified)
    # Typical clear sky transmittance ≈ 0.75 for direct normal
    transmittance = 0.75 ** air_mass
    
    # Direct normal irradiance
    direct_normal = SOLAR_CONSTANT * transmittance
    
    # Global horizontal irradiance (accounts for sun angle)
    global_horizontal = direct_normal * sin_altitude
    
    # Apply cloud cover attenuation (roughly 70-80% reduction per cloud level)
    cloud_factor = 1 - (0.75 * cloud_cover)
    
    irradiance = global_horizontal * cloud_factor
    
    return max(0, irradiance)


def calculate_daily_energy(day_of_year: int, cloud_cover: float = 0.0) -> dict:
    """
    Calculate total daily solar energy in Buenos Aires.
    
    Args:
        day_of_year: Day of year (1-365)
        cloud_cover: Cloud coverage factor (0.0 = clear, 1.0 = fully cloudy)
    
    Returns:
        Dictionary with hourly irradiance and daily total energy
    """
    hourly_data = []
    total_energy = 0
    
    for hour in range(24):
        irradiance = calculate_solar_energy_per_m2(day_of_year, hour + 0.5, cloud_cover)
        hourly_data.append({
            'hour': hour,
            'irradiance_w_m2': round(irradiance, 2)
        })
        total_energy += irradiance  # Cumulative (1 hour intervals)
    
    return {
        'day_of_year': day_of_year,
        'hourly_irradiance': hourly_data,
        'daily_energy_wh_m2': round(total_energy, 2),
        'daily_energy_kwh_m2': round(total_energy / 1000, 2)
    }


def get_current_solar_irradiance() -> float:
    """Get current solar irradiance in Buenos Aires."""
    tz = timezone('America/Argentina/Buenos_Aires')
    now = datetime.now(tz)
    day_of_year = now.timetuple().tm_yday
    hour_of_day = now.hour + now.minute / 60
    
    return calculate_solar_energy_per_m2(day_of_year, hour_of_day)


# Example usage
if __name__ == "__main__":
    # Example: Calculate for summer day (day 355, late December)
    summer_day = 355
    irradiance_at_noon = calculate_solar_energy_per_m2(summer_day, 12)
    print(f"Summer noon irradiance: {irradiance_at_noon:.2f} W/m²")
    
    # Daily energy for a clear summer day
    daily = calculate_daily_energy(summer_day, cloud_cover=0.0)
    print(f"\nDaily energy (clear): {daily['daily_energy_kwh_m2']:.2f} kWh/m²")
    
    # Current irradiance
    current = get_current_solar_irradiance()
    print(f"\nCurrent solar irradiance: {current:.2f} W/m²")
