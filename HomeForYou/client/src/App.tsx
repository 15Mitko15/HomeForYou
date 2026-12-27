import { CitiesProvider } from "./contexts/citiesContext";
import { CurrentUserProvider } from "./contexts/CurrentUser";
import { NeighborhoodsProvider } from "./contexts/neighborhoodContext";
import { FavoritesProvider } from "./contexts/favoritesContext";
import Router from "./pages/router";

export function App() {
  return (
    <CurrentUserProvider>
      <CitiesProvider>
        <NeighborhoodsProvider>
          <FavoritesProvider>
            <Router />
          </FavoritesProvider>
        </NeighborhoodsProvider>
      </CitiesProvider>
    </CurrentUserProvider>
  );
}
