import { useEffect, useState } from "react";
import { getTrialSignups } from "../../services/api";
import styles from "./SignupsTable.module.css";

// The backend saves times in UTC without the "Z", so we add it
function toDate(value) {
    return new Date(value + "Z");
}

// "2018-05-01" → 8
function ageFrom(dateOfBirth) {
    if (!dateOfBirth) return "";
    const birth = new Date(dateOfBirth);
    const today = new Date();
    let age = today.getFullYear() - birth.getFullYear();
    const hadBirthday =
        today.getMonth() > birth.getMonth() ||
        (today.getMonth() === birth.getMonth() && today.getDate() >= birth.getDate());
    if (!hadBirthday) age -= 1;
    return age;
}

export default function SignupsTable() {
    const [signups, setSignups] = useState([]);
    const [search, setSearch] = useState("");
    const [error, setError] = useState(null);

    useEffect(() => {
        getTrialSignups()
            .then(setSignups)
            .catch((err) => setError(err.message));
    }, []);

    const term = search.trim().toLowerCase();
    const filtered = signups.filter((s) =>
        [s.student_name, s.contact_name, s.phone, s.email].join(" ").toLowerCase().includes(term)
    );

    return (
        <section className={styles.card}>
            <div className={styles.top}>
                <input
                    type="search"
                    className={styles.search}
                    placeholder="🔍 Search name, phone, or email..."
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                />
                <span className={styles.count}>
                    {filtered.length} sign-up{filtered.length === 1 ? "" : "s"}
                </span>
            </div>

            {error && <p className={styles.error}>{error}</p>}

            {filtered.length === 0 ? (
                <p className={styles.empty}>{term ? "No matches." : "No sign-ups yet."}</p>
            ) : (
                <div className={styles.tableWrap}>
                    <table className={styles.table}>
                        <thead>
                            <tr>
                                <th>Signed</th>
                                <th>Student</th>
                                <th>Contact</th>
                                <th>Phone</th>
                                <th>Email</th>
                            </tr>
                        </thead>
                        <tbody>
                            {filtered.map((s) => (
                                <tr key={s.waiver_id}>
                                    <td className={styles.muted}>
                                        {toDate(s.signed_at).toLocaleDateString(undefined, {
                                            month: "short",
                                            day: "numeric",
                                        })}
                                    </td>
                                    <td>
                                        <strong>{s.student_name}</strong>
                                        {s.date_of_birth && (
                                            <span className={styles.muted}> ({ageFrom(s.date_of_birth)})</span>
                                        )}
                                    </td>
                                    <td>{s.contact_name || "—"}</td>
                                    <td>
                                        {s.phone ? <a href={`tel:${s.phone}`}>{s.phone}</a> : "—"}
                                    </td>
                                    <td>
                                        {s.email ? <a href={`mailto:${s.email}`}>{s.email}</a> : "—"}
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}
        </section>
    );
}