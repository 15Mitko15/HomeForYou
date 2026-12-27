import { Container, Typography } from "@mui/material";
import { ErrorContainer } from "../components/errorContainer";
import { PropertyList } from "../components/property-list";
import { useFavorites } from "../contexts/favoritesContext";

export default function FavoritesPage() {
  const { favorites, loading, error } = useFavorites();

  return (
    <Container maxWidth="md" sx={{ py: 6 }}>
      <Typography variant="h4" component="h1" fontWeight="bold" gutterBottom>
        Your favorites
      </Typography>

      {!!error && (
        <ErrorContainer message="Could not load your favorites. Please try again." />
      )}
      {!error && !loading && favorites.length === 0 && (
        <Typography>
          Nothing here yet. Use the heart on a listing to save it.
        </Typography>
      )}

      <PropertyList properties={favorites} />
    </Container>
  );
}
