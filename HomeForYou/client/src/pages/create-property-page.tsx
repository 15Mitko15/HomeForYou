import { useNavigate } from "react-router-dom";
import { PropertyForm } from "../components/property-form";
import { propertyService } from "../services/property";

export default function CreatePropertyPage() {
  const navigate = useNavigate();

  return (
    <PropertyForm
      title="Post property"
      subtitle="Fill out the details of your new property."
      submitLabel="Create Property"
      errorMessage="Something went wrong while creating the property."
      onSubmit={async (property) => {
        await propertyService.createNewProperty(property);
        navigate("/");
      }}
    />
  );
}
