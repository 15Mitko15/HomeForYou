import { CitiesProvider } from "./contexts/citiesContext";
import { CurrentUserProvider } from "./contexts/CurrentUser";
import { NeighborhoodsProvider } from "./contexts/neighborhoodContext";
import { PropertiesProvider } from "./contexts/propertiesContext";
import Router from "./pages/router";

export function App() {
  return (
    <CurrentUserProvider>
      <CitiesProvider>
        <NeighborhoodsProvider>
          <PropertiesProvider>
            <Router />
          </PropertiesProvider>
        </NeighborhoodsProvider>
      </CitiesProvider>
    </CurrentUserProvider>
  );
}
