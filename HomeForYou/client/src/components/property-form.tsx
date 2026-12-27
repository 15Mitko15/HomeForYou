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
import { PropertyWriteSchema } from "../schemas/propertySchema";
import { ErrorContainer } from "./errorContainer";
import { useCities } from "../contexts/citiesContext";
import { useNeighborhoods } from "../contexts/neighborhoodContext";

// The city only narrows down the neighborhoods, so it is not sent to the API.
type PropertyFormValues = Omit<PropertyWriteSchema, "neighborhood_id"> & {
  city_id: number | "";
  neighborhood_id: number | "";
};

interface PropertyFormProps {
  title: string;
  subtitle: string;
  submitLabel: string;
  errorMessage: string;
  initialValues?: PropertyFormValues;
  onSubmit: (property: PropertyWriteSchema) => Promise<void>;
}

export function PropertyForm({
  title,
  subtitle,
  submitLabel,
  errorMessage,
  initialValues,
  onSubmit,
}: PropertyFormProps) {
  const {
    register,
    control,
    handleSubmit,
    watch,
    setValue,
    formState: { errors },
  } = useForm<PropertyFormValues>({
    defaultValues: initialValues ?? { city_id: "", neighborhood_id: "" },
  });

  const { trigger, error, loading } = useAsyncAction(
    async ({ description, price, area, neighborhood_id }: PropertyFormValues) => {
      await onSubmit({
        description,
        price,
        area,
        neighborhood_id: Number(neighborhood_id),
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
            {title}
          </Typography>
          <Typography
            variant="body1"
            color="text.secondary"
            align="center"
            sx={{ mb: 3 }}
          >
            {subtitle}
          </Typography>

          <form onSubmit={handleSubmit(trigger)}>
            <TextField
              fullWidth
              label="Description"
              margin="normal"
              {...register("description", {
                required: "Description is required",
                validate: (value) =>
                  !!value.trim() || "Description is required",
                maxLength: {
                  value: 2000,
                  message: "Description must be at most 2000 characters",
                },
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
                max: { value: 1_000_000_000, message: "Price is too high" },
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
                max: { value: 1_000_000, message: "Area is too large" },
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
              {loading ? <CircularProgress size={24} /> : submitLabel}
            </Button>

            {!!error && <ErrorContainer message={errorMessage} />}
          </form>
        </CardContent>
      </Card>
    </Container>
  );
}
