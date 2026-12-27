import { CircularProgress, Container } from "@mui/material";
import { useNavigate, useParams } from "react-router-dom";
import { ErrorContainer } from "../components/errorContainer";
import { PropertyForm } from "../components/property-form";
import { useCurrentUser } from "../contexts/CurrentUser";
import { useFavorites } from "../contexts/favoritesContext";
import { useNeighborhoods } from "../contexts/neighborhoodContext";
import { useAsync } from "../hooks/useAsync";
import { propertyService } from "../services/property";

export default function EditPropertyPage() {
  const id = Number(useParams().id);
  const navigate = useNavigate();
  const user = useCurrentUser();
  const { reload: reloadFavorites } = useFavorites();
  const { neighborhoods } = useNeighborhoods();

  const { data: property, error } = useAsync(async () => {
    const { result } = await propertyService.getPropertyById(id);
    return result;
  }, [id]);

  if (error || (property && property.user_id !== user?.userId)) {
    return (
      <Container maxWidth="sm">
        <ErrorContainer message="This listing does not exist, or it is not yours to edit." />
      </Container>
    );
  }

  const neighborhood = neighborhoods.find(
    (n) => n.id === property?.neighborhood_id
  );

  // The form reads its initial values once, so wait until they are complete.
  if (!property || !neighborhood) {
    return (
      <Container sx={{ textAlign: "center", mt: 4 }}>
        <CircularProgress />
      </Container>
    );
  }

  return (
    <PropertyForm
      title="Edit property"
      subtitle="Change the details of your listing."
      submitLabel="Save changes"
      errorMessage="Something went wrong while saving the property."
      initialValues={{
        description: property.description,
        price: property.price,
        area: property.area,
        city_id: neighborhood.city_id,
        neighborhood_id: neighborhood.id,
      }}
      onSubmit={async (changes) => {
        await propertyService.updateProperty(id, changes);
        reloadFavorites();
        navigate("/");
      }}
    />
  );
}
