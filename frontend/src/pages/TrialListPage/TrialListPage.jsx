import SignupsTable from "../../components/SignupsTable/SignupsTable";
import styles from "./TrialListPage.module.css";

export default function TrialListPage() {
    return (
        <div className={styles.page}>
            <h1 className={styles.heading}>Trial List</h1>
            <SignupsTable />
        </div>
    );
}