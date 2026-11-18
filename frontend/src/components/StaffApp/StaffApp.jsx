import { useEffect, useState } from "react";
import HealthCheck from "../HealthCheck/HealthCheck";
import NavBar from "../NavBar/NavBar";
import InventoryPage from "../../pages/InventoryPage/InventoryPage";
import SalesPage from "../../pages/SalesPage/SalesPage";
import { checkHealth } from "../../services/api";
import styles from "./StaffApp.module.css";

export default function StaffApp() {
    const [status, setStatus] = useState("checking");
    const [page, setPage] = useState("inventory");

    useEffect(() => {
        checkHealth().then(setStatus);
    }, []);

    return (
        <div>
            <header className={styles.header}>
                <h1 className={styles.title}>Academy Staff</h1>
            </header>
            <HealthCheck status={status} />
            <NavBar current={page} onChange={setPage} />

            {page === "inventory" && <InventoryPage />}
            {page === "sales" && <SalesPage />}
        </div>
    );
}