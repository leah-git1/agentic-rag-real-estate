# setup_and_install.md

# Setup and Installation

## Requirements

Before running the project ensure the following tools are installed:

- .NET 8 SDK
- Visual Studio / VS Code / Rider
- SQL Server or configured database
- Git

## Clone the Repository


git clone <repository-url>


## Open the Solution

Open the solution file:


WebApiShop.sln


## Restore Dependencies

Run:


dotnet restore


This downloads all NuGet dependencies.

## Build the Project


dotnet build


## Run the API


dotnet run --project WebApiShop


The API will start locally.

Typical local address:


https://localhost:5001


## Swagger (if enabled)

If Swagger is configured you can access API documentation at:


/swagger


Example:


https://localhost:5001/swagger


## Running Tests

Execute:


dotnet test