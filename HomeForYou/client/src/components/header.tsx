import { AppBar, Button, Toolbar, Typography } from "@mui/material";
import { Link as RouterLink } from "react-router-dom";
import { useCurrentUser } from "../contexts/CurrentUser";
import { authService } from "../services/auth";

export function Header() {
  const user = useCurrentUser();

  return (
    <AppBar position="static">
      <Toolbar sx={{ gap: 1 }}>
        <Typography
          variant="h6"
          component={RouterLink}
          to="/"
          sx={{ flexGrow: 1, color: "inherit", textDecoration: "none" }}
        >
          HomeForYou
        </Typography>

        {user ? (
          <>
            <Button color="inherit" component={RouterLink} to="/create">
              Post property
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
