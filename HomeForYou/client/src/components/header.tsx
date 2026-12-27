import { AppBar, Button, Toolbar, Typography } from "@mui/material";
import { Link as RouterLink } from "react-router-dom";
import { useCurrentUser } from "../contexts/CurrentUser";
import { authService } from "../services/auth";

export function Header() {
  const user = useCurrentUser();

  return (
    <AppBar position="static">
      <Toolbar sx={{ gap: 1, flexWrap: "wrap", py: { xs: 1, sm: 0 } }}>
        <Typography
          variant="h6"
          component={RouterLink}
          to="/"
          sx={{ flexGrow: 1, width: { xs: "100%", sm: "auto" }, color: "inherit", textDecoration: "none" }}
        >
          HomeForYou
        </Typography>

        {user ? (
          <>
            <Button color="inherit" component={RouterLink} to="/create">
              Post property
            </Button>
            <Button color="inherit" component={RouterLink} to="/favorites">
              Favorites
            </Button>
            <Typography>{user.username}</Typography>
            <Button color="inherit" onClick={() => authService.logout()}>
              Log out
            </Button>
          </>
        ) : (
          <>
            <Button color="inherit" component={RouterLink} to="/login">
              Login
            </Button>
            <Button color="inherit" component={RouterLink} to="/register">
              Register
            </Button>
          </>
        )}
      </Toolbar>
    </AppBar>
  );
}
