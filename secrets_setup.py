import getpass

from databricks.sdk import WorkspaceClient
from databricks.sdk.service import workspace


# ============================================================
# CONFIGURATION
# ============================================================

SECRET_SCOPE = "database"
SECRET_KEY = "lakebase-url"


# ============================================================
# MAIN
# ============================================================

def main():

    client = WorkspaceClient()


    # --------------------------------------------------------
    # CREATE SECRET SCOPE
    # --------------------------------------------------------

    try:

        client.secrets.create_scope(
            scope=SECRET_SCOPE
        )

        print(
            f"Created secret scope: {SECRET_SCOPE}"
        )

    except Exception:

        print(
            f"Secret scope already exists: "
            f"{SECRET_SCOPE}"
        )


    # --------------------------------------------------------
    # GET LAKEBASE URL
    # --------------------------------------------------------

    lakebase_url = getpass.getpass(
        "Enter your Lakebase PostgreSQL URL: "
    )


    if not lakebase_url:

        raise ValueError(
            "Lakebase URL cannot be empty."
        )


    # --------------------------------------------------------
    # STORE SECRET
    # --------------------------------------------------------

    client.secrets.put_secret(
        scope=SECRET_SCOPE,
        key=SECRET_KEY,
        string_value=lakebase_url
    )


    print()
    print(
        f"Successfully stored:"
    )

    print(
        f"  Scope : {SECRET_SCOPE}"
    )

    print(
        f"  Key   : {SECRET_KEY}"
    )


    # --------------------------------------------------------
    # GRANT READ ACCESS TO WORKSPACE USERS
    # --------------------------------------------------------

    try:

        client.secrets.put_acl(
            scope=SECRET_SCOPE,
            principal="users",
            permission=workspace.AclPermission.READ
        )

        print()
        print(
            "Granted READ access to workspace users."
        )

    except Exception as e:

        print()
        print(
            "Could not automatically grant "
            "workspace-user access."
        )

        print(e)


    print()
    print(
        "Secret setup complete."
    )

    print()
    print(
        "IMPORTANT:"
    )

    print(
        "Make sure your Databricks App's "
        "service principal has READ access "
        "to this secret scope."
    )


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()