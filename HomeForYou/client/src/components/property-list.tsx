import { useState } from "react";
import {
  Box,
  Button,
  Card,
  Dialog,
  DialogActions,
  DialogContent,
  DialogContentText,
  DialogTitle,
  IconButton,
  Stack,
  Typography,
} from "@mui/material";
import DeleteOutlinedIcon from "@mui/icons-material/DeleteOutlined";
import EditOutlinedIcon from "@mui/icons-material/EditOutlined";
import FavoriteIcon from "@mui/icons-material/Favorite";
import FavoriteBorderIcon from "@mui/icons-material/FavoriteBorder";
import HomeOutlinedIcon from "@mui/icons-material/HomeOutlined";
import { Link as RouterLink } from "react-router-dom";
import { useCities } from "../contexts/citiesContext";
import { useCurrentUser } from "../contexts/CurrentUser";
import { useFavorites } from "../contexts/favoritesContext";
import { useNeighborhoods } from "../contexts/neighborhoodContext";
import { useAsyncAction } from "../hooks/useAsyncAction";
import { PropertySchema } from "../schemas/propertySchema";
import { favoriteService } from "../services/favorite";
import { propertyService } from "../services/property";
import { ErrorContainer } from "./errorContainer";
import { makeStyles } from "./make-styles";

const styles = makeStyles({
  card: {
    display: "flex",
    flexWrap: { xs: "wrap", sm: "nowrap" },
    alignItems: "center",
    justifyContent: "flex-end",
    columnGap: 3,
    p: { xs: 2, sm: 0 },
    pr: { sm: 2 },
  },
  imagePlaceholder: {
    width: 160,
    height: 120,
    flexShrink: 0,
    display: { xs: "none", sm: "flex" },
    alignItems: "center",
    justifyContent: "center",
    color: "text.secondary",
    borderRight: 1,
    borderColor: "divider",
  },
  details: {
    flexGrow: 1,
    width: { xs: "100%", sm: "auto" },
    minWidth: 0,
    overflowWrap: "anywhere",
  },
  actions: { display: "flex", flexShrink: 0 },
});

interface PropertyListProps {
  properties: PropertySchema[];
  onDeleted?: () => void;
}

export function PropertyList({ properties, onDeleted }: PropertyListProps) {
  const user = useCurrentUser();
  const { cities } = useCities();
  const { neighborhoods } = useNeighborhoods();
  const { favorites, reload: reloadFavorites } = useFavorites();
  const [toDelete, setToDelete] = useState<PropertySchema | null>(null);

  const toggle = useAsyncAction(async (id: number, isFavorite: boolean) => {
    if (isFavorite) {
      await favoriteService.removeFavorite(id);
    } else {
      await favoriteService.addFavorite(id);
    }
    reloadFavorites();
  });

  const remove = useAsyncAction(async (id: number) => {
    try {
      await propertyService.deleteProperty(id);
    } finally {
      setToDelete(null);
    }
    reloadFavorites();
    onDeleted?.();
  });

  const location = (property: PropertySchema) => {
    const neighborhood = neighborhoods.find(
      ({ id }) => id === property.neighborhood_id
    );
    const city = cities.find(({ id }) => id === neighborhood?.city_id);
    return neighborhood && city ? `${neighborhood.name}, ${city.name}` : "";
  };

  return (
    <Stack spacing={2} sx={{ width: "100%" }}>
      {!!toggle.error && (
        <ErrorContainer message="Could not update your favorites. Please try again." />
      )}
      {!!remove.error && (
        <ErrorContainer message="Could not delete the listing. Please try again." />
      )}

      {properties.map((property) => {
        const isFavorite = favorites.some(({ id }) => id === property.id);

        return (
          <Card key={property.id} component="article" sx={styles.card}>
            <Box sx={styles.imagePlaceholder}>
              <HomeOutlinedIcon sx={{ fontSize: 56 }} />
            </Box>

            <Box sx={styles.details}>
              <Typography variant="h6" component="h3">
                {property.description}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                ${property.price.toLocaleString("en-US")} · {property.area} m²
              </Typography>
              <Typography variant="body2" color="text.secondary">
                {location(property)}
              </Typography>
            </Box>

            {user && (
              <Box sx={styles.actions}>
                {property.user_id === user.userId && (
                  <>
                    <IconButton
                      aria-label="Edit listing"
                      component={RouterLink}
                      to={`/property/${property.id}/edit`}
                    >
                      <EditOutlinedIcon />
                    </IconButton>
                    <IconButton
                      aria-label="Delete listing"
                      onClick={() => setToDelete(property)}
                    >
                      <DeleteOutlinedIcon />
                    </IconButton>
                  </>
                )}
                <IconButton
                  aria-label={
                    isFavorite ? "Remove from favorites" : "Add to favorites"
                  }
                  color={isFavorite ? "error" : "default"}
                  disabled={toggle.loading}
                  onClick={() => toggle.trigger(property.id, isFavorite)}
                >
                  {isFavorite ? <FavoriteIcon /> : <FavoriteBorderIcon />}
                </IconButton>
              </Box>
            )}
          </Card>
        );
      })}

      <Dialog open={!!toDelete} onClose={() => setToDelete(null)}>
        <DialogTitle>Delete this listing?</DialogTitle>
        <DialogContent>
          <DialogContentText>
            “{toDelete?.description}” will be deleted for good.
          </DialogContentText>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setToDelete(null)}>Cancel</Button>
          <Button
            color="error"
            disabled={remove.loading}
            onClick={() => toDelete && remove.trigger(toDelete.id)}
          >
            Delete
          </Button>
        </DialogActions>
      </Dialog>
    </Stack>
  );
}
