import {
  Button,
  Card,
  CardContent,
  CircularProgress,
  Container,
  MenuItem,
  TextField,
  Typography,
} from "@mui/material";
import { Controller, useForm } from "react-hook-form";
import { useAsyncAction } from "../hooks/useAsyncAction";
import { PropertyCreationSchema } from "../schemas/propertySchema";
import { ErrorContainer } from "../components/errorContainer";
import { propertyService } from "../services/proprty";
import { useCurrentUser } from "../contexts/CurrentUser";
import { useCities } from "../contexts/citiesContext";
import { useNeighborhoods } from "../contexts/neighborhoodContex";
import { AuthError } from "../errors";

// The city only narrows down the neighborhoods, so it is not sent to the API.
type CreatePropertyForm = Omit<
  PropertyCreationSchema,
  "user_id" | "neighborhood_id"
> & {
  city_id: number | "";
  neighborhood_id: number | "";
};

export default function CreatePropertyPage() {
  const {
    register,
    control,
    handleSubmit,
    watch,
    setValue,
    formState: { errors },
  } = useForm<CreatePropertyForm>({
    defaultValues: { city_id: "", neighborhood_id: "" },
  });

  const user = useCurrentUser();

  const { trigger, error, loading } = useAsyncAction(
    async ({ description, price, area, neighborhood_id }: CreatePropertyForm) => {
      if (!user) {
        throw new AuthError();
      }

      await propertyService.createNewProperty({
        description,
        price,
        area,
        neighborhood_id: Number(neighborhood_id),
        user_id: user.userId,
      });
    }
  );

  const selectedCity = watch("city_id");

  const { cities } = useCities();
  const { neighborhoods } = useNeighborhoods();

  return (
    <Container
      maxWidth="sm"
      sx={{ display: "flex", alignItems: "center", minHeight: "100vh" }}
    >
      <Card sx={{ width: "100%", boxShadow: 4, borderRadius: 3 }}>
        <CardContent sx={{ p: 4 }}>
          <Typography
            variant="h4"
            fontWeight="bold"
            gutterBottom
            align="center"
          >
            Post property
          </Typography>
          <Typography
            variant="body1"
            color="text.secondary"
            align="center"
            sx={{ mb: 3 }}
          >
            Fill out the details of your new property.
          </Typography>

          <form onSubmit={handleSubmit(trigger)}>
            <TextField
              fullWidth
              label="Description"
              margin="normal"
              {...register("description", {
                required: "Description is required",
              })}
              error={!!errors.description}
              helperText={errors.description?.message}
            />

            <TextField
              fullWidth
              label="Price"
              type="number"
              margin="normal"
              {...register("price", {
                valueAsNumber: true,
                required: "Price is required",
                min: { value: 1, message: "Price must be greater than 0" },
              })}
              error={!!errors.price}
              helperText={errors.price?.message}
            />

            <TextField
              fullWidth
              label="Area (m²)"
              type="number"
              margin="normal"
              {...register("area", {
                valueAsNumber: true,
                required: "Area is required",
                min: { value: 1, message: "Area must be greater than 0" },
              })}
              error={!!errors.area}
              helperText={errors.area?.message}
            />

            <Controller
              name="city_id"
              control={control}
              rules={{ required: "City is required" }}
              render={({ field: { ref, onChange, ...field } }) => (
                <TextField
                  {...field}
                  inputRef={ref}
                  onChange={(event) => {
                    onChange(event);
                    setValue("neighborhood_id", "");
                  }}
                  select
                  fullWidth
                  label="City"
                  margin="normal"
                  error={!!errors.city_id}
                  helperText={errors.city_id?.message}
                >
                  {cities.map((city) => (
                    <MenuItem key={city.id} value={city.id}>
                      {city.name}
                    </MenuItem>
                  ))}
                </TextField>
              )}
            />

            {selectedCity && (
              <Controller
                name="neighborhood_id"
                control={control}
                rules={{ required: "Neighborhood is required" }}
                render={({ field: { ref, ...field } }) => (
                  <TextField
                    {...field}
                    inputRef={ref}
                    select
                    fullWidth
                    label="Neighborhood"
                    margin="normal"
                    error={!!errors.neighborhood_id}
                    helperText={errors.neighborhood_id?.message}
                  >
                    {neighborhoods
                      .filter(({ city_id }) => city_id === selectedCity)
                      .map((neighborhood) => (
                        <MenuItem key={neighborhood.id} value={neighborhood.id}>
                          {neighborhood.name}
                        </MenuItem>
                      ))}
                  </TextField>
                )}
              />
            )}

            <Button
              fullWidth
              variant="contained"
              type="submit"
              sx={{ mt: 3, py: 1.5 }}
              disabled={loading}
            >
              {loading ? <CircularProgress size={24} /> : "Create Property"}
            </Button>

            {!!error && (
              <ErrorContainer
                message={
                  error instanceof AuthError
                    ? "Please log in to post a property."
                    : "Something went wrong while creating the property."
                }
              />
            )}
          </form>
        </CardContent>
      </Card>
    </Container>
  );
}
