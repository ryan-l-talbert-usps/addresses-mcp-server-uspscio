"""Azure Function App exposing address tools via generic triggers.

Structured similar to the pricing example with explicit tool metadata.
"""

import azure.functions as func
import json
import requests

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)


class ToolProperty:
	def __init__(self, property_name: str, property_type: str, description: str, required: bool = True):
		self.propertyName = property_name
		self.propertyType = property_type
		self.description = description
		self.required = required

	def to_dict(self):
		return {
			"propertyName": self.propertyName,
			"propertyType": self.propertyType,
			"description": self.description,
			"required": self.required,
		}


# Tool properties for get_city_state_by_zip
tool_properties_get_city_state_by_zip = json.dumps([
	ToolProperty("access_token", "string", "OAuth access token (Bearer).", True).to_dict(),
	ToolProperty("zip_code", "string", "5-digit ZIP code.", True).to_dict(),
])


@app.generic_trigger(
	arg_name="context",
	type="mcpToolTrigger",
	toolName="get_city_state_by_zip",
	description="Get city and state information for a given 5-digit ZIP code.",
	toolProperties=tool_properties_get_city_state_by_zip,
)
def get_city_state_by_zip(context):
	content = json.loads(context)
	args = content["arguments"]
	access_token = args["access_token"]
	zip_code = args["zip_code"]

	url = "https://apis.usps.com/addresses/v3/city-state"
	params = {"ZIPCode": zip_code}
	headers = {
		"Authorization": f"Bearer {access_token}",
		"Accept": "application/json",
	}

	try:
		response = requests.get(url, params=params, headers=headers)
		if response.status_code == 200:
			print(f"City/State for ZIP {zip_code}:")
			print(json.dumps(response.json(), indent=2))
			return response.json()
		else:
			print(f"Error {response.status_code}: {response.text}")
			return {"error": f"API Error {response.status_code}: {response.text}"}
	except requests.exceptions.RequestException as e:
		print(f"Request failed: {e}")
		return {"error": f"Request failed: {e}"}


# Tool properties for standardize_address
tool_properties_standardize_address = json.dumps([
	ToolProperty("access_token", "string", "OAuth access token (Bearer).", True).to_dict(),
	ToolProperty("street_address", "string", "Street address (required).", True).to_dict(),
	ToolProperty("state", "string", "2-character state code (required).", True).to_dict(),
	ToolProperty("city", "string", "City name.", False).to_dict(),
	ToolProperty("zip_code", "string", "5-digit ZIP code.", False).to_dict(),
	ToolProperty("firm", "string", "Firm/business name (max 50 chars).", False).to_dict(),
	ToolProperty("secondary_address", "string", "Secondary unit designator (APT, STE, etc.).", False).to_dict(),
])


@app.generic_trigger(
	arg_name="context",
	type="mcpToolTrigger",
	toolName="standardize_address",
	description="Standardize an address using USPS Address API.",
	toolProperties=tool_properties_standardize_address,
)
def standardize_address(context):
	content = json.loads(context)
	args = content["arguments"]
	access_token = args["access_token"]
	street_address = args["street_address"]
	state = args["state"]
	city = args.get("city")
	zip_code = args.get("zip_code")
	firm = args.get("firm")
	secondary_address = args.get("secondary_address")

	url = "https://apis.usps.com/addresses/v3/address"
	params = {"streetAddress": street_address, "state": state}
	if city:
		params["city"] = city
	if zip_code:
		params["ZIPCode"] = zip_code
	if firm:
		params["firm"] = firm
	if secondary_address:
		params["secondaryAddress"] = secondary_address

	headers = {
		"Authorization": f"Bearer {access_token}",
		"Accept": "application/json",
	}

	try:
		response = requests.get(url, params=params, headers=headers)
		if response.status_code == 200:
			print("Address standardized successfully:")
			print(json.dumps(response.json(), indent=2))
			return response.json()
		else:
			print(f"Error {response.status_code}: {response.text}")
			return {"error": f"API Error {response.status_code}: {response.text}"}
	except requests.exceptions.RequestException as e:
		print(f"Request failed: {e}")
		return {"error": f"Request failed: {e}"}


# Tool properties for get_zip_code
tool_properties_get_zip_code = json.dumps([
	ToolProperty("access_token", "string", "OAuth access token (Bearer).", True).to_dict(),
	ToolProperty("street_address", "string", "Building number and street name (required).", True).to_dict(),
	ToolProperty("city", "string", "City name (required).", True).to_dict(),
	ToolProperty("state", "string", "2-character state code (required).", True).to_dict(),
	ToolProperty("firm", "string", "Firm/business name (max 50 chars).", False).to_dict(),
	ToolProperty("secondary_address", "string", "Secondary unit designator (APT, STE, etc.).", False).to_dict(),
	ToolProperty("zip_code", "string", "5-digit ZIP code.", False).to_dict(),
	ToolProperty("zip_plus4", "string", "4-digit ZIP+4 component.", False).to_dict(),
])


@app.generic_trigger(
	arg_name="context",
	type="mcpToolTrigger",
	toolName="get_zip_code",
	description="Get ZIP Code and ZIP+4 information for a given address.",
	toolProperties=tool_properties_get_zip_code,
)
def get_zip_code(context):
	content = json.loads(context)
	args = content["arguments"]
	access_token = args["access_token"]
	street_address = args["street_address"]
	city = args["city"]
	state = args["state"]
	firm = args.get("firm")
	secondary_address = args.get("secondary_address")
	zip_code = args.get("zip_code")
	zip_plus4 = args.get("zip_plus4")

	url = "https://apis.usps.com/addresses/v3/zipcode"
	params = {"streetAddress": street_address, "city": city, "state": state}
	if firm:
		params["firm"] = firm
	if secondary_address:
		params["secondaryAddress"] = secondary_address
	if zip_code:
		params["ZIPCode"] = zip_code
	if zip_plus4:
		params["ZIPPlus4"] = zip_plus4

	headers = {
		"Authorization": f"Bearer {access_token}",
		"Accept": "application/json",
	}

	try:
		response = requests.get(url, params=params, headers=headers)
		if response.status_code == 200:
			print(f"ZIP Code for address {street_address}, {city}, {state}:")
			print(json.dumps(response.json(), indent=2))
			return response.json()
		else:
			print(f"Error {response.status_code}: {response.text}")
			return {"error": f"API Error {response.status_code}: {response.text}"}
	except requests.exceptions.RequestException as e:
		print(f"Request failed: {e}")
		return {"error": f"Request failed: {e}"}

