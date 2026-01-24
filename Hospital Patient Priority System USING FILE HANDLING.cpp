 #include <iostream>
#include <fstream>
using namespace std;
struct node {
    string name;
    int priority;
    node* next;
};
class queuelist {
    node* front;
    node* rear;
public:
    queuelist() {
        front = rear = NULL;
        filedata();  
    }
  
    void addPatient(string name, int priority) {
        node* newNode = new node;
        newNode->name = name;
        newNode->priority = priority;
        newNode->next = NULL;

        if (front == NULL) {
            front = rear = newNode;
        }
        else if (priority < front->priority) {
            newNode->next = front;
            front = newNode;
        }
        else {
            node* temp = front;
            while (temp->next != NULL && temp->next->priority <= priority) {
                temp = temp->next;
            }
            newNode->next = temp->next;
            temp->next = newNode;

            if (newNode->next == NULL)
                rear = newNode;
        }

        saveFile();  
        cout << "Patient added successfully!\n";
    }
    void NextPatient() {
        if (front == NULL)
            cout << "No patients in queue.\n";
        else
            cout << "Next Patient: " << front->name
                 << " (Priority " << front->priority << ")\n";
    }
    void treatPatient() {
        if (front == NULL) {
            cout << "No patients to treat.\n";
        } else {
            node* temp = front;
            cout << "Treating patient: " << temp->name << endl;
            front = front->next;
            delete temp;

            if (front == NULL)
                rear = NULL;

            saveFile();
        }
    }
    void displayPatients() {
        if (front == NULL) {
            cout << "No patients available.\n";
        } else {
            node* temp = front;
            cout << "\n--- Patient List (By Priority) ---\n";
            while (temp != NULL) {
                cout << temp->name << " - Priority " << temp->priority << endl;
                temp = temp->next;
            }
        }
    }
    // -------- FILE HANDLING --------
    void saveFile() {
        ofstream file("patients.txt");
        node* temp = front;
        while (temp != NULL) {
            file << temp->name << " " << temp->priority << endl;
            temp = temp->next;
        }
        file.close();
    }
    void filedata() {
        ifstream file("patients.txt");
        string name;
        int priority;
        while (file >> name >> priority) {
            addPatient(name, priority);
        }
        file.close();
    }
};
int main() {
    queuelist q;
    int choice;
    string name;
    int priority;
    while (true) {
        cout << "\n==== Hospital Patient Priority System ====\n";
        cout << "1. Add Patient\n";
        cout << "2. Show Next Patient\n";
        cout << "3. Treat Patient\n";
        cout << "4. Show All Patients\n";
        cout << "5. Exit\n";
        cout << "Enter choice: ";
        cin >> choice;
        switch (choice) {
        case 1:
            cout << "Enter patient name: ";
            cin >> name;
            cout << "Enter priority (1=Emergency, 2=Serious, 3=Normal): ";
            cin >> priority;
            q.addPatient(name, priority);
            break;
        case 2:
            q.NextPatient();
            break;
        case 3:
            q.treatPatient();
            break;
        case 4:
            q.displayPatients();
            break;
        case 5:
            cout << "Exiting system...\n";
            return 0;
        default:
            cout << "Invalid choice!\n";
        }
    }
}
